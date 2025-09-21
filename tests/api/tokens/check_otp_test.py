import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.tokens.tokens import PrepareCheckOtp, PrepareCheckOtpOcra, ResultResponse
from src.common.enum_common.email_titles import EmailTitles
from src.common.enum_common.http_request_type import HttpRequestType
from src.common.enum_common.pin_format import PinFormat


@allure.suite("Check OTP tests")
class TestCheckOtp:

    @pytest.mark.regress
    def test_check_otp_smart_hotp(self, api, db, smart):
        """
        Steps:
            1. Create Smart token with HOTP OATH using API
            2. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            3. Validate the response

        Expected result:
            1. OTP of the token was successfully checked
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        response = api.tokens.check_otp(smart)
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    def test_check_otp_smart_ocra(self, api, db, smart):
        """
        Steps:
            1. Create Smart token with OCRA OATH using API
            2. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            3. Validate the response

        Expected result:
            1. OTP of the Smart OCRA token was successfully checked
        """
        db_response = db.tokens.get_random_smart_ocra()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        auth_response = api.tokens.start_check_otp(smart.token_id_body).json()
        smart.challenge = auth_response["challenge"]
        expected_auth_response = PrepareCheckOtpOcra(
            name=smart.name,
            token_type=smart.token_type,
            serial_number=smart.serial_number,
            challenge=smart.challenge
        ).body
        api.tokens.validate_response(auth_response, expected_auth_response)
        smart.generate_otp_with_existing_token()
        response = api.tokens.finish_check_otp(smart.object_id, smart.otp_challenge_body).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.regress
    def test_check_otp_without_pin_if_token_has_pin(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with HOTP OATH from DB
            2. Add a PIN to the token via API
            3. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            4. Validate the response

        Expected result:
            1. OTP of the token with PIN was successfully checked without specifying the PIN
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        if not smart.pin:
            smart.pin, smart.pin_format, smart.use_pin = "1234", PinFormat.PIN_BEFORE_OTP, True
            api.tokens.manage_pin(smart.object_id, smart.manage_pin_body)
        response = api.tokens.check_otp(smart)
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.negative
    def test_check_otp_with_pin_if_token_has_pin(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with TOTP OATH from DB
            2. Add a PIN to the token via API
            3. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            4. Validate the response

        Expected result:
            1. Returns the response about invalid OTP, if send an OTP + PIN
        """
        db_response = db.tokens.get_random_smart_totp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        if not smart.pin:
            smart.pin, smart.pin_format, smart.use_pin = "1234", PinFormat.PIN_BEFORE_OTP, True
            api.tokens.manage_pin(smart.object_id, smart.manage_pin_body)
        auth_response = api.tokens.start_check_otp(smart.token_id_body).json()
        expected_auth_response = PrepareCheckOtp(
            name=smart.name,
            token_type=smart.token_type,
            serial_number=smart.serial_number
        ).body
        api.tokens.validate_response(auth_response, expected_auth_response)
        smart.otp = smart.pin + smart.generate_otp_with_existing_token()
        response = api.tokens.finish_check_otp(smart.object_id, smart.otp_body).json()
        expected_response = ResultResponse(result=False).body
        api.tokens.validate_response(response, expected_response)

    def test_check_otp_of_token_with_bypass(self, api, db, smart):
        """
        Steps:
            1. Get a random Smart token with TOTP OATH from the DB
            2. Activate token bypass via API
            3. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            4. Validate the response

        Expected result:
            1. OTP check was successful with valid OTP of the token with bypass that was ignored
        """
        db_response = db.tokens.get_random_smart_totp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.activate_bypass(smart.object_id)
        response = api.tokens.check_otp(smart)
        api.tokens.deactivate_bypass(smart.object_id)
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.negative
    def test_check_otp_of_token_with_bypass_invalid_otp(self, api, db, smart):
        """
        Steps:
            1. Get a random Smart token with TOTP OATH from the DB
            2. Activate token bypass via API
            3. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            4. Validate the response

        Expected result:
            1. Return the response about invalid OTP
        """
        db_response = db.tokens.get_random_smart_totp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.activate_bypass(smart.object_id)
        response = api.tokens.check_otp(smart, "123456")
        api.tokens.deactivate_bypass(smart.object_id)
        expected_response = ResultResponse(result=False).body
        api.tokens.validate_response(response, expected_response)

    def test_check_otp_with_blocked_token_with_bypass_and_pin(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with bypass and a PIN from DB
            2. Block it using API
            2. Send a POST request to /api/request/ to start OTP check and
               send a POST request to /api/request/ to finish OTP check
            3. Validate the response

        Expected result:
            1. OTP check was successful with valid OTP of the blocked token with bypass and PIN
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.activate_bypass(smart.object_id)
        api.tokens.block_token(smart.object_id)
        if not smart.pin:
            smart.pin, smart.pin_format, smart.use_pin = "1234", PinFormat.PIN_BEFORE_OTP, True
            api.tokens.manage_pin(smart.object_id, smart.manage_pin_body)
        response = api.tokens.check_otp(smart)
        api.tokens.deactivate_bypass(smart.object_id)
        api.tokens.unblock_token(smart.object_id)
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.regress
    def test_verify_response_of_start_check_otp_mail_token(self, api, db, mail):
        """
        Steps:
            1. Get a random Mail token from the DB
            2. Send a POST request to /api/request/ to start OTP check
            3. Validate the response

        Expected result:
            1. Return the correct response
        """
        token_info = db.tokens.get_random_mail(json_output=True)[0]
        mail.parse_db_token_info(token_info)
        auth_response = api.tokens.start_check_otp(mail.token_id_body).json()
        expected_auth_response = PrepareCheckOtp(
            name=mail.name,
            token_type=mail.token_type,
            serial_number=mail.serial_number
        ).body
        api.tokens.validate_response(auth_response, expected_auth_response)
        otp_email = api.tokens.mailhog.get_last_mail_by_title_kind_and_target(
            api.tokens.mailhog.enum.TO, mail.serial_number, EmailTitles.OTP
        )
        mail.otp = api.tokens.mailhog.get_otp_from_mail(otp_email, mail.digits)
        response = api.tokens.finish_check_otp(mail.object_id, mail.otp_body).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", ["x", 0.5, -1])
    def test_start_check_otp_with_invalid_id(self, api, token_id, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to start OTP check
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        token.object_id = token_id
        endpoint = api.tokens.endpoints.tokens.verification_start
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.start_check_otp(token.token_id_body, expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_start_check_otp_with_non_existing_id(self, api, token_id, token, expected_code=404):
        """
        Steps:
            1. Send a POST request to /api/request/ to start OTP check
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        token.object_id = token_id
        response = api.tokens.start_check_otp(token.token_id_body, expected_code)
        api.tokens.validate_response_reason(response, api.tokens.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.DELETE,
            HttpRequestType.PUT,
            HttpRequestType.PATCH,
            HttpRequestType.GET,
        ]
    )
    def test_start_check_otp_with_unsupported_request_type(self, api, db, request_type, token, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/ to start OTP check
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        token.object_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        endpoint = api.tokens.endpoints.tokens.verification_start
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.start_check_otp(token.token_id_body, expected_code, request_type).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("key", ["id", "key", "otp", "", " ", None])
    def test_start_check_otp_with_invalid_payload(self, api, key, expected_code=400):
        """
        Steps:
            1. Send a POST request to /tokens/enrollment with invalid payload
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        data = {key: 1}
        endpoint = api.tokens.endpoints.tokens.verification_start
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.start_check_otp(data, expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", ["test", "_", "%20"])
    def test_finish_check_otp_with_invalid_token_id(self, api, token_id, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to finish OTP check
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        token.otp = "123456"
        endpoint = api.tokens.endpoints.tokens.check_otp.format(token_id=token_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.finish_check_otp(token_id, token.otp_body, expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_finish_check_otp_with_non_existing_token_id(self, api, token_id, token, expected_code=404):
        """
        Steps:
            1. Send a POST request to /api/request/ to finish OTP check
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        token.otp = "123456"
        endpoint = api.tokens.endpoints.tokens.check_otp.format(token_id=token_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.finish_check_otp(token_id, token.otp_body, expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.DELETE,
            HttpRequestType.PUT,
            HttpRequestType.PATCH,
            HttpRequestType.GET
        ]
    )
    def test_finish_check_otp_with_unsupported_request_type(self, api, db, request_type, token, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /tokens/authentication/<token_id>/finish to finish OTP check
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        token.object_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        token.otp = "123456"
        endpoint = api.tokens.endpoints.tokens.check_otp.format(token_id=token.object_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.finish_check_otp(token.object_id, token.otp_body, expected_code, request_type).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "key",
        [
            "OTP",
            "key",
            "value",
            "",
            " ",
            None
        ]
    )
    def test_finish_check_otp_with_invalid_payload(self, api, db, key, smart, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ with invalid payload
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        data = {key: "123456"}
        smart.object_id = db.tokens.get_random_smart_hotp(json_output=True)[0]["id"]
        api.tokens.start_check_otp(smart.token_id_body).json()
        endpoint = api.tokens.endpoints.tokens.check_otp.format(token_id=smart.object_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.finish_check_otp(smart.object_id, data, expected_code).json()
        api.tokens.validate_error_response(response, expected_response)
