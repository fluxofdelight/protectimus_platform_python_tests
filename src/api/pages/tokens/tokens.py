from typing import Optional

import allure
import pyotp
from requests import Session

from src.api.pages.base_api import BaseAPI
from src.common.enum_common.email_titles import EmailTitles
from src.common.enum_common.oath_type import OtpType
from src.common.general_utils import insert_token_data_into_json
from src.common.ocra import OCRA
from src.configs.config import ConfigWrapper


class Tokens(BaseAPI):

    def __init__(self, session: Optional[Session], config):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        self.ocra = OCRA()
        super().__init__(self.session, self.config)

    @allure.step("Send an API request to /api/request")
    def get_tokens(self, response_size=1000, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.default,
            request_type or self.requests_type.GET,
            params=f"size={response_size}",
            expected_code=expected_code
        )
        return response

    @allure.step("Send an API request to /api/request")
    def get_tokens_quantity(self, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.total, request_type or self.requests_type.GET, expected_code=expected_code
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def get_token_by_id(self, token_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.by_id.format(token_id=token_id),
            request_type or self.requests_type.GET,
            expected_code=expected_code,
        )
        return response

    def add_smart(self, enrollment_data, token_model, otp=None, expected_code=200):
        enrollment_response = self.token_enrollment(enrollment_data, expected_code).json()
        if expected_code != 200:
            return enrollment_response
        enrollment_id = enrollment_response["enrollmentId"]
        uri = enrollment_response["request"]["qr"]
        secret_key = self.api_utils.uri_parser(uri)["secret"]
        if token_model.oath_type.lower() == OtpType.TOTP.lower():
            token_model.otp = otp or pyotp.TOTP(
                secret_key, digits=token_model.digits, digest=token_model.algorithm[4:], interval=token_model.period
            ).now()
            response = self.finish_token_creation(
                enrollment_id, token_model.otp_body, expected_code
            ).json()
            insert_token_data_into_json(enrollment_response, response)
            return {"response": response, "enrollment_id": enrollment_id, "secret": secret_key}
        elif token_model.oath_type.lower() == OtpType.HOTP.lower():
            counter = int(self.api_utils.uri_parser(uri)["counter"])
            token_model.otp = otp or pyotp.HOTP(
                secret_key, digits=token_model.digits, digest=token_model.algorithm[4:], initial_count=0
            ).at(counter)
            response = self.finish_token_creation(
                enrollment_id, token_model.otp_body, expected_code
            ).json()
            insert_token_data_into_json(enrollment_response, response)
            return {"response": response, "enrollment_id": enrollment_id, "secret": secret_key}
        elif token_model.oath_type.lower() == OtpType.OCRA.lower():
            challenge = enrollment_response["request"]["challenge"]
            token_model.otp = otp or self.ocra.generate_ocra(
                secret_key, challenge, algorithm=token_model.algorithm[4:], digits=token_model.digits
            )
            response = self.finish_token_creation(
                enrollment_id, token_model.otp_body, expected_code
            ).json()
            insert_token_data_into_json(enrollment_response, response)
            return {"response": response, "enrollment_id": enrollment_id, "secret": secret_key}
        else:
            raise Exception(f"Invalid OATH type. Provided: {token_model.oath_type}. Can be TOTP, HOTP, OCRA")

    def add_mail(self, enrollment_data, token_model, otp=None, expected_code=200):
        enrollment_response = self.token_enrollment(enrollment_data, expected_code).json()
        if expected_code != 200:
            return enrollment_response
        enrollment_id = enrollment_response["enrollmentId"]
        otp_email = self.mailhog.get_last_mail_by_title_kind_and_target(
            self.mailhog.enum.TO, token_model.serial_number, EmailTitles.OTP
        )
        token_model.otp = otp or self.mailhog.get_otp_from_mail(otp_email, token_model.digits)
        response = self.finish_token_creation(enrollment_id, token_model.otp_body, expected_code).json()
        return {"response": response, "enrollment_id": enrollment_id}


    @allure.step("Send an API request to /api/request")
    def token_enrollment(self, enrollment_data, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.enrollment,
            request_type or self.requests_type.POST,
            json=enrollment_data,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send an API request to /api/request")
    def finish_token_creation(self, enrollment_id, request_body, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.finish.format(enrollment_id=enrollment_id),
            request_type or self.requests_type.POST,
            json=request_body,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send an API request to /api/request")
    def delete_token(self, token_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.by_id.format(token_id=token_id),
            request_type or self.requests_type.DELETE,
            expected_code=expected_code,
        )
        return response

    def check_otp(self, token_model, otp=None, expected_code=200):
        auth_response = self.start_check_otp(token_model.token_id_body, expected_code).json()
        self.validate_response(auth_response["serialNumber"], token_model.serial_number)
        token_model.otp = otp or token_model.generate_otp_with_existing_token()
        response = self.finish_check_otp(token_model.object_id, token_model.otp_body, expected_code).json()
        return response

    @allure.step("Send an API request to /api/request")
    def start_check_otp(self, request_body, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.tokens.verification_start,
            request_type or self.requests_type.POST,
            json=request_body,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send an API request to /api/request")
    def finish_check_otp(
        self,
        token_id,
        request_body,
        expected_code=200,
        request_type=None
    ):
        response = self.make_request(
            self.endpoints.tokens.check_otp.format(token_id=token_id),
            request_type or self.requests_type.POST,
            json=request_body,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send an API request to /api/request")
    def sync_token(self, token_model, otp=None, expected_code=200, request_type=None):
        token_model.otp = otp or token_model.generate_otp_with_existing_token()
        response = self.make_request(
            self.endpoints.tokens.sync.format(token_id=token_model.object_id),
            request_type or self.requests_type.POST,
            json=token_model.sync_body,
            expected_code=expected_code,
        )
        return response
