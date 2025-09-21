from datetime import datetime, timezone

import allure
from loguru import logger as log
from requests import Session

from src.api.endpoints.api_endpoints import ApiEndpoints
from src.api.pages.mailhog import Mailhog
from src.api.responses.auth.auth import InvalidOtpFinishAuth, SuccessCommit, SuccessCommitBypassed
from src.api.responses.tokens.tokens import BypassedFinishAuth, SuccessFinishAuth
from src.common.api_utils import APIUtils
from src.common.enum_common.email_titles import EmailTitles
from src.common.enum_common.http_errors import HttpErrors
from src.common.enum_common.http_request_type import HttpRequestType
from src.common.enum_common.oath_type import OathType
from src.common.enum_common.pin_format import PinFormat
from src.common.enum_common.token_type import TokenType
from src.common.general_utils import validate_actual_and_expected_results
from src.configs.config import ConfigWrapper
from src.db.db_methods import DatabaseMethods
from src.models.token.token_model import TokenModel


class BaseAPI:

    def __init__(self, session: Session, config):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        self.endpoints = ApiEndpoints(config.api)
        self.requests_type = HttpRequestType()
        self.mailhog = Mailhog(self.session, config.mailhog)
        self.api_utils = APIUtils(self.session, None)
        self.http_errors = HttpErrors()
        self.model = TokenModel(DatabaseMethods(), None, None)

        self.session.headers.update(
            {"Origin": self.config.api.api_url, "Host": self.config.api.api_url.strip("http:").strip("/")}
        )

    @allure.step("Make an API request")
    def make_request(
        self,
        url: str,
        request_type: str,
        data=None,
        json=None,
        file=None,
        headers=None,
        params=None,
        expected_code=200,
        validate_status_code=True,
        allow_redirects=True,
        timeout=20,
        set_session=False,
        _log=True
    ):
        if request_type not in self.requests_type.__all__:
            raise ValueError(f"Unsupported request with type: {request_type}. Please validate or update method")
        request = getattr(self.session, request_type)
        request_kwargs = {
            "url": url,
            "data": data,
            "json": json,
            "headers": headers,
            "files": file,
            "params": params,
            "timeout": timeout,
            "allow_redirects": allow_redirects
        }
        self._json_content_type(request_kwargs)
        response = self._request(request, request_kwargs, request_type, _log)
        if set_session:
            csrf_token = response.cookies.get("XSRF-TOKEN")
            session_id, session_id_ss = response.cookies.get("SESSIONID"), response.cookies.get("SESSIONID-SS")
            if session_id_ss and not session_id:
                session_id = self.session.cookies.get("SESSIONID")
            if (session_id or session_id_ss) and response.status_code in (200, 412):
                self._set_cookie_header(csrf_token, session_id, session_id_ss)
        response = self._412_handling(response, request, request_kwargs, request_type) \
            if response.status_code == 412 else response
        if validate_status_code:
            self.validate_http_status_code(response, url, expected_code)
        return response

    def _set_cookie_header(self, csrf_token, session_id=None, session_id_ss=None):
        _session_id = f"; SESSIONID={session_id}" if session_id else ""
        _session_id_ss = f"; SESSIONID-SS={session_id_ss}" if session_id_ss else ""
        cookie = f"XSRF-TOKEN={csrf_token}{_session_id}{_session_id_ss}"
        self.session.headers.update({"Cookie": cookie, "XSRF-TOKEN": csrf_token})

    @staticmethod
    def _request(request, request_kwargs, request_type, _log=True):
        log.info(
            f">>>>> Request with type [{request_type.upper()}] will be sent to url [{request_kwargs['url']}]."
            f"\nProperties: data - {request_kwargs['data']}, json - {request_kwargs['json']}, "
            f"file - {request_kwargs['files']}, params - {request_kwargs['params']}"
        ) if _log else None
        response = request(**request_kwargs)
        log.info(
            f"<<<<< Response received. HTTP status code: [{response.status_code}]. "
            f"Response: \n[{response.content}]"
        ) if _log else None
        return response

    @allure.step("Validate 2FA")
    def _validate_2fa(self, response, request, request_kwargs, request_type):  # noqa: C901
        serial, auth_id = response.json()["serialNumber"], response.json()["authId"]
        db_response = DatabaseMethods().tokens.get_all_token_info_by_serial(serial, json_output=True)[0]
        self.model.parse_db_token_info(db_response)

        def _get_otp():
            if self.model.token_type in TokenType.tokens_with_secret:
                if self.model.oath_type in OathType.OCRA:
                    self.model.challenge = response.json()["request"]["challenge"]
                self.model.get_token_secret()
                self.model.generate_otp_with_existing_token()
                if self.model.otp in self.model.previous_otps:
                    self.regenerate_otp(self.model)
            elif self.model.token_type == TokenType.software.MAIL:
                otp_email = self.mailhog.get_last_mail_by_title_kind_and_target(
                    self.mailhog.enum.TO, self.model.serial_number, EmailTitles.OTP
                )
                self.model.otp = self.mailhog.get_otp_from_mail(otp_email, self.model.digits)
            elif self.model.token_type == TokenType.software.SMS:
                self.model.otp = self.api_utils.get_otp_from_sms(self.model.serial_number)
            elif self.model.token_type == TokenType.software.BOT:
                raise NotImplementedError
            else:
                raise ValueError(f"Unsupported token type: {self.model.token_type}")
            if self.model.pin and self.model.use_pin:
                self.model.buffer_otp = self.model.otp
                self.model.otp = self.model.otp + self.model.pin if self.model.pin_format == PinFormat.PIN_AFTER_OTP \
                    else self.model.pin + self.model.otp
            else:
                self.model.buffer_otp = None

        temp_bypass = db_response["disabled_until"] > datetime.now(timezone.utc) \
            if db_response["disabled_until"] else False
        _get_otp() if db_response["enabled"] or not temp_bypass \
            else self.model.s.random_number_with_n_digits(return_str=True)

        if "/login/" in response.url:
            endpoint = self.endpoints.auth
            csrf_token, session_id = response.cookies.get("XSRF-TOKEN"), response.cookies.get("SESSIONID")
            session_id_ss = response.cookies.get("SESSIONID-SS")
            if session_id_ss and not session_id:
                session_id = self.session.cookies.get("SESSIONID")
            self._set_cookie_header(csrf_token, session_id, session_id_ss)
            log.info(f">>>>> 2FA request will be sent to URL [{endpoint.mfa_finish}], OTP [{self.model.otp}]")
            mfa_response = self.session.post(endpoint.mfa_finish, json=self.model.otp_body).json()
            if mfa_response == InvalidOtpFinishAuth().body:
                self.regenerate_otp(self.model)
                mfa_response = self.session.post(endpoint.mfa_finish, json=self.model.otp_body).json()
            log.info(f"<<<<< 2FA Response received: \n[{mfa_response}]")
            expected_mfa_response = BypassedFinishAuth().body if not db_response["enabled"] or temp_bypass \
                else SuccessFinishAuth().body
            self.validate_response(mfa_response, expected_mfa_response)
            log.info(f">>>>> 2FA confirm request will be sent to URL [{endpoint.mfa_confirm}]")
            expected_confirm_response = SuccessCommitBypassed().body if not db_response["enabled"] or temp_bypass \
                else SuccessCommit().body
            confirm_response = self.session.post(endpoint.mfa_confirm).json()
            log.info(f"<<<<< 2FA confirm response received: \n[{confirm_response}]")
            self.validate_response(confirm_response, expected_confirm_response)
            self.model.previous_otps.append(self.model.buffer_otp or self.model.otp)
            response.status_code, response.reason = 200, "OK"
            return response
        else:
            endpoint = self.endpoints.tokens.finish_auth.format(auth_id=auth_id)
            log.info(f">>>>> 2FA request will be sent to URL [{endpoint}], OTP [{self.model.otp}]")
            expected_mfa_response = BypassedFinishAuth().body if not db_response["enabled"] or temp_bypass \
                else SuccessFinishAuth().body
            mfa_response = self.session.post(endpoint, json=self.model.otp_body).json()
            if mfa_response == InvalidOtpFinishAuth().body:
                self.regenerate_otp(self.model)
                mfa_response = self.session.post(endpoint, json=self.model.otp_body).json()
            log.info(f"<<<<< Response received: \n[{mfa_response}]")
            self.validate_response(mfa_response, expected_mfa_response)
            self.model.previous_otps.append(self.model.buffer_otp or self.model.otp)
            headers = {"mfa-id": response.headers["MFA-ID"], "crbc": response.headers["CRBC"]}
            request_kwargs["headers"] = {**request_kwargs["headers"], **headers} if request_kwargs["headers"] \
                else headers
            new_response = self._request(request, request_kwargs, request_type)
            return new_response

    def _412_handling(self, response, request, request_kwargs, request_type):
        if response.content:
            new_response = self._validate_2fa(response, request, request_kwargs, request_type)
        else:
            csrf_token = self.session.get(self.endpoints.auth.csrf, allow_redirects=False).json()['token']
            self._set_cookie_header(csrf_token)
            new_response = self._request(request, request_kwargs, request_type)
            if new_response.status_code == 412:
                new_response = self._validate_2fa(new_response, request, request_kwargs, request_type)
        return new_response

    def _json_content_type(self, request_kwargs):
        if request_kwargs["json"] and self.session.headers.get("Content-Type") != "application/json":
            self.session.headers.update({"Content-Type": "application/json"})
        if not request_kwargs["json"] and not request_kwargs["data"] and self.session.headers.get("Content-Type"):
            self.session.headers.pop("Content-Type")

    @staticmethod
    def regenerate_otp(token_model):
        if token_model.oath_type in OathType.TOTP:
            token_model.totp_offset += 1
            token_model.generate_otp_with_existing_token(counter_offset=token_model.totp_offset)
        elif token_model.oath_type in OathType.HOTP:
            token_model.counter += 1
            token_model.generate_otp_with_existing_token()

    @staticmethod
    @allure.step("Validate actual and expected HTTP status code")
    def validate_http_status_code(response, url, expected_code: int = 200):
        if expected_code != response.status_code:
            raise AssertionError(
                f"Expected status code [{expected_code}] != [{response.status_code}] "
                f"actual status code from endpoint [{url}]\n"
                f"Response content: \n[{response.content}]\nRequest body: \n[{response.request.body}]"
            )

    @staticmethod
    @allure.step("Validate actual and expected responses")
    def validate_response(actual, expected, negative=False, _in=False, _log=True):
        return validate_actual_and_expected_results(actual, expected, negative, _in, _log)

    @allure.step("Validate actual and expected error responses")
    def validate_error_response(self, actual, expected):
        # Cut down the timestamp because of the difference in seconds
        actual["timestamp"] = actual["timestamp"][:-13]
        if actual["timestamp"] != expected["timestamp"]:
            if expected["timestamp"][-2:] == "59":
                hours_corrected = str(int(expected["timestamp"][-5:-3]) + 1)
                expected["timestamp"] = expected["timestamp"][:-5] + hours_corrected + ":00"
            else:
                expected["timestamp"] = expected["timestamp"][:-1] + str(int(expected["timestamp"][-1]) + 1) \
                    if expected["timestamp"][-2] == "0" \
                    else expected["timestamp"][:-2] + str(int(expected["timestamp"][-2:]) + 1)
            if actual["timestamp"] != expected["timestamp"]:
                raise AssertionError(
                    f'Cannot validate timestamp. Actual: {actual["timestamp"]}. '
                    f'Expected: {expected["timestamp"]}\nExpected result have to be specified before the'
                    f'actual response in negative cases. Check the test for errors'
                )
            else:
                self.validate_response(actual, expected)
        else:
            self.validate_response(actual, expected)

    @allure.step("Validate actual and expected response reason")
    def validate_response_reason(self, response, expected_reason="OK"):
        self.validate_response(response.reason, expected_reason)
