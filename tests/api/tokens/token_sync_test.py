import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.tokens.tokens import ResultResponse
from src.common.enum_common.http_request_type import HttpRequestType
from src.common.enum_common.pin_format import PinFormat


@allure.suite("Token sync tests")
class TestTokenSync:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_sync_smart_hotp(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with HOTP OATH from DB
            2. Send a POST request to /api/request/ to sync the token
            3. Validate the response

        Expected result:
            1. Token was successfully synchronized
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    def test_sync_smart_ocra(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with OCRA OATH from DB
            2. Send a POST request to /api/request/ to sync the token
            3. Validate the response

        Expected result:
            1. Token was successfully synchronized
        """
        db_response = db.tokens.get_random_smart_ocra()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        smart.challenge = "123456"
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.regress
    def test_sync_without_pin_if_token_has_pin(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with TOTP OATH from DB
            2. Add PIN to the token via API
            3. Send a POST request to /api/request/ to sync the token
            4. Validate the response

        Expected result:
            1. Token was successfully synchronized without specifying a PIN
        """
        db_response = db.tokens.get_random_smart_totp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        if not smart.pin:
            smart.pin, smart.pin_format, smart.use_pin = "1234", PinFormat.PIN_BEFORE_OTP, True
            api.tokens.manage_pin(smart.object_id, smart.manage_pin_body)
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_sync_with_pin_if_token_has_pin(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with HOTP OATH from DB
            2. Add PIN to the token via API
            3. Send a POST request to /api/request/ to sync the token
            4. Validate the response

        Expected result:
            1. Token cannot be synchronized with a PIN
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        if not smart.pin:
            smart.pin, smart.pin_format, smart.use_pin = "1234", PinFormat.PIN_BEFORE_OTP, True
            api.tokens.manage_pin(smart.object_id, smart.manage_pin_body)
        response = api.tokens.sync_token(smart, smart.pin + "123456").json()
        expected_response = ResultResponse(result=False).body
        api.tokens.validate_response(response, expected_response)

    def test_sync_with_token_bypass_valid_otp(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with HOTP OATH from DB
            2. Activate token bypass via API
            3. Send a POST request to /api/request/ to sync the token
            4. Validate the response

        Expected result:
            1. Token with bypass was successfully synchronized
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.activate_bypass(smart.object_id)
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)
        api.tokens.deactivate_bypass(smart.object_id)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_sync_with_token_bypass_invalid_otp(self, api, db, smart):
        """
        Steps:
            1. Get a random Smart token with bypass from the DB
            2. Send a POST request to /api/request/ to sync the token
            3. Validate the response

        Expected result:
            1. Token with bypass cannot be synchronized with an invalid OTP
        """
        smart.object_id = db.tokens.get_random_smart_totp()[0]["id"]
        api.tokens.activate_bypass(smart.object_id)
        response = api.tokens.sync_token(smart, "123456").json()
        expected_response = ResultResponse(result=False).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.deactivate_bypass(smart.object_id)

    def test_sync_with_blocked_token(self, api, db, smart):
        """
        Steps:
            1. Get random Smart token with HOTP OATH from DB
            2. Block the token via API
            3. Send a POST request to /api/request/ to sync the token
            4. Validate the response

        Expected result:
            1. Blocked token was successfully synchronized
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.block_token(smart.object_id)
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    def test_sync_with_blocked_token_with_bypass(self, api, db, smart):
        """
        Steps:
            1. Create Smart token with HOTP OATH with bypass and block it using API
            2. Send a POST request to /api/request/ to sync the token
            3. Validate the response

        Expected result:
            1. Blocked token with bypass was successfully synchronized
        """
        db_response = db.tokens.get_random_smart_hotp()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        api.tokens.block_token(smart.object_id)
        api.tokens.activate_bypass(smart.object_id)
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)
        api.tokens.unblock_token(smart.object_id)
        api.tokens.deactivate_bypass(smart.object_id)

    @pytest.mark.negative
    def test_verify_sync_impossible_with_mail_token(self, api, db, mail, expected_code=400):
        """
        Steps:
            1. Get a random Mail token from the DB
            2. Send a POST request to /api/request/ to sync the token
            3. Validate the error response

        Expected result:
            1. Synchronization is impossible with a Mail token
        """
        mail.object_id = db.tokens.get_random_mail(json_output=True)[0]["id"]
        endpoint = api.tokens.endpoints.tokens.sync.format(token_id=mail.object_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.sync_token(mail, "123456", expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.parametrize("challenge", ["1", "!@#$%^&*()_+", "123456789", "x", "  "])
    def test_sync_with_valid_challenge(self, api, db, challenge, smart):
        """
            Steps:
                1. Get a random Smart token with OCRA OATH from the DB
                2. Send a POST request to /api/request/ to sync the token
                3. Validate the error response

            Expected result:
                1. Token wasn't synchronized with invalid challenge
            """
        db_response = db.tokens.get_random_smart_ocra()[0]
        smart.parse_db_token_info(db_response)
        smart.get_token_secret()
        smart.challenge = challenge
        response = api.tokens.sync_token(smart).json()
        expected_response = ResultResponse().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0.5, -1, "x"])
    def test_sync_with_invalid_id(self, api, db, token_id, smart, expected_code=400):
        f"""
        Steps:
            1. Send a POST request to /api/request/ to sync the token
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        smart.object_id = token_id
        endpoint = api.tokens.endpoints.tokens.sync.format(token_id=token_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.sync_token(smart, "123456", expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_sync_with_non_existing_id(self, api, db, token_id, smart, expected_code=404):
        f"""
        Steps:
            1. Send a POST request to /api/request/ to sync the token
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        smart.object_id = token_id
        response = api.tokens.sync_token(smart, "123456", expected_code)
        api.tokens.validate_response_reason(response, api.tokens.http_errors.get_error_from_code(expected_code))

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
    def test_sync_with_unsupported_request_type(self, api, db, request_type, smart, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/ to sync the token
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        smart.object_id = db.tokens.get_random_smart_totp(json_output=True)[0]["id"]
        endpoint = api.tokens.endpoints.tokens.sync.format(token_id=smart.object_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.sync_token(smart, "123456", expected_code, request_type).json()
        api.tokens.validate_error_response(response, expected_response)
