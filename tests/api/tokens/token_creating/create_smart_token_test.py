import allure
import pytest

from common.db_to_api_format import tokens_db_to_api_format as _format
from src.api.responses.base import ErrorResponse
from src.api.responses.tokens.tokens import InvalidOtpEnrollmentFinish, SuccessEnrollmentFinish
from src.common import string_utils as s
from src.common.enum_common.algorithms import Algorithms, HmacAlgorithms
from src.common.enum_common.oath_type import OtpType
from src.common.enum_common.password_encoding_type import PasswordEncodingType
from src.common.enum_common.pin_format import PinFormat
from src.models.token.tokens.smart_model import SmartModel


@allure.suite("Smart token creating tests")
class TestCreateSmart:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_create_default_smart(self, api, db, smart):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate several fields in DB

        Expected result:
            1. Smart token has been successfully created
        """
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(
            (
                db_response["type"],
                db_response["key_algo"],
                db_response["token_type"],
                db_response["serial_number"][:4],
                db_response["digits"],
                db_response["time_interval"],
                db_response["enabled"],
                db_response["pin"]
            ), (
                _format.token_type_new[smart.token_type],
                _format.algo[smart.algorithm],
                _format.oath_type[smart.oath_type],
                smart.serial_number,
                smart.digits,
                smart.period,
                smart.enabled,
                smart.pin
            )
        )

    @pytest.mark.regress
    def test_create_smart_totp_with_period_60_sec(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate the period in DB

        Expected result:
            1. Smart token has been successfully created with a valid period
        """
        smart = SmartModel(db, api, token)
        smart.period = 60
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["time_interval"], smart.period)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "period",
        [
            None,
            "",
            " ",
            "x",
            0,
            1,
            29,
            45,
            90,
        ]
    )
    def test_create_smart_totp_with_invalid_period(self, api, db, period, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.period = period
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.regress
    def test_create_smart_hotp_8otp_sha512(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate several fields in DB

        Expected result:
            1. Smart token has been successfully created
        """
        smart = SmartModel(db, api, token)
        smart.oath_type, smart.digits, smart.algorithm = OtpType.HOTP, 8, HmacAlgorithms.SHA512
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(
            (
                db_response["type"],
                db_response["key_algo"],
                db_response["token_type"],
                db_response["serial_number"][:4],
                db_response["digits"],
                db_response["enabled"],
                db_response["pin"]
            ), (
                _format.token_type_new[smart.token_type],
                _format.algo[smart.algorithm],
                _format.oath_type[smart.oath_type],
                smart.serial_number,
                smart.digits,
                smart.enabled,
                smart.pin
            )
        )

    @pytest.mark.negative
    def test_create_smart_hotp_with_custom_period(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate the period in DB

        Expected result:
            1. HOTP Smart token has been successfully created with a custom period
        """
        smart = SmartModel(db, api, token)
        smart.oath_type, smart.period = OtpType.HOTP, 150
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["time_interval"], smart.period)

    @pytest.mark.regress
    def test_create_smart_ocra_sha256(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate several fields in DB

        Expected result:
            1. Smart token has been successfully created
        """
        smart = SmartModel(db, api, token)
        smart.oath_type, smart.algorithm = OtpType.OCRA, HmacAlgorithms.SHA256
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(
            (
                db_response["type"],
                db_response["key_algo"],
                db_response["token_type"],
                db_response["serial_number"][:4],
                db_response["enabled"],
                db_response["pin"]
            ), (
                _format.token_type_new[smart.token_type],
                _format.algo[smart.algorithm],
                _format.oath_type[smart.oath_type],
                smart.serial_number,
                smart.enabled,
                smart.pin
            )
        )

    @pytest.mark.negative
    def test_create_smart_ocra_with_custom_period(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate the period in DB

        Expected result:
            1. OCRA Smart token has been successfully created with a custom period
        """
        smart = SmartModel(db, api, token)
        smart.oath_type, smart.period = OtpType.OCRA, 300
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["time_interval"], smart.period)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_smart_invalid_otp(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment with invalid OTP
            2. Validate the error response

        Expected result:
            1. Returns the correct error response about invalid OTP
        """
        smart = SmartModel(db, api, token)
        response = api.tokens.add_smart(smart.enrollment_body, smart, smart.s.random_number_with_n_digits())["response"]
        expected_response = InvalidOtpEnrollmentFinish().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("otp", [12345, 12345678901234567, "x", " ", None])
    def test_create_smart_invalid_otp_format(self, api, db, otp, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment with invalid OTP
            2. Validate the error response

        Expected result:
            1. Returns the correct error response about invalid OTP format
        """
        smart = SmartModel(db, api, token)
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, otp, expected_code)["response"]
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("length", [None, "", " ", 0, 1, 5, 7, 9])
    def test_create_smart_with_invalid_length(self, api, db, length, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.digits = length
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "oath_type",
        [
            None,
            "",
            " ",
            "test",
            "otp",
            0,
            1
        ]
    )
    def test_create_smart_with_invalid_oath_type(self, api, db, oath_type, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.oath_type = oath_type
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "algorithm",
        [
            None,
            "",
            " ",
            "test",
            "HmacMD5",
            "HmacSHA3",
            "HmacSHA3-256",
            "HmacSHA224",
            "HMACSHA1",
            Algorithms.SHA1,
            Algorithms.SHA256,
            Algorithms.SHA512,
            PasswordEncodingType.MD5,
            0,
            1
        ]
    )
    def test_create_smart_with_invalid_algorithm(self, api, db, algorithm, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.algorithm = algorithm
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "pin, pin_format",
        [
            ("9999", PinFormat.PIN_AFTER_OTP),
            ("0000", PinFormat.PIN_BEFORE_OTP),
        ]
    )
    def test_create_smart_with_valid_pin(self, api, db, pin, pin_format, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate the PIN in DB

        Expected result:
            1. Smart token has been successfully created with a valid PIN
        """
        smart = SmartModel(db, api, token)
        smart.pin, smart.pin_format = pin, pin_format
        response = api.tokens.add_smart(smart.pin_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(
            (db_response["pin"], db_response["pin_otp_format"]), (pin, _format.pin_format[pin_format])
        )

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "pin, pin_format",
        [
            ("123", PinFormat.PIN_AFTER_OTP),
            ("12345", PinFormat.PIN_AFTER_OTP),
            ("test", PinFormat.PIN_AFTER_OTP),
            ("    ", PinFormat.PIN_AFTER_OTP),
            ("1", PinFormat.PIN_BEFORE_OTP),
            ("12", PinFormat.PIN_BEFORE_OTP),
            ("123x", PinFormat.PIN_BEFORE_OTP),
            ("test", PinFormat.PIN_BEFORE_OTP),
            ("1234", "PIN_IN_OTP"),
            ("1234", "PIN"),
            ("1234", ""),
        ]
    )
    def test_create_smart_with_invalid_pin(self, api, db, pin, pin_format, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.pin, smart.pin_format = pin, pin_format
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.pin_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "name",
        [
            f"{s.random_name(50)}",
            f"{s.random_name(1)}",
            f"{s.random_name(4)}_!@#$%^&*()+<>?.,/|`~=",
            f"smart {s.random_name(3)} {s.random_name(5)}",
            f"{s.random_name(4)}_смарт",
            f"  {s.random_name()}  ",  # strips in UI

        ]
    )
    def test_create_smart_with_valid_name(self, api, db, name, smart):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate the name in DB

        Expected result:
            1. Smart token has been successfully created with a valid PIN
        """
        smart.name = name
        response = api.tokens.add_smart(smart.enrollment_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["name"], name)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "name",
        [
            None,
            "",
            "   ",
            f"{s.random_name(51)}",
        ]
    )
    def test_create_smart_with_invalid_name(self, api, db, name, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.name = name
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.enrollment_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.regress
    def test_create_smart_with_user_assignment(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Smart token has been created in DB
            4. Validate that the token has been assigned to the user in the DB

        Expected result:
            1. Smart token has been successfully created and assigned to the user
        """
        smart = SmartModel(db, api, token)
        smart.user_id = db.users.get_random_user(json_output=True)[0]["id"]
        response = api.tokens.add_smart(smart.user_body, smart)["response"]
        db_response = db.tokens.get_all_info_of_last_created_token(json_output=True)[0]
        api.tokens.validate_response(db_response["id"], response["tokenId"])
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["user_id"], smart.user_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", ["x", -1])
    def test_create_smart_with_user_assignment_negative(self, api, db, user_id, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.user_id = user_id
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.user_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 9999999])
    def test_create_smart_with_non_existing_user_assignment(self, api, db, user_id, token, expected_code=404):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Smart token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        smart = SmartModel(db, api, token)
        smart.user_id = user_id
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_smart(smart.user_body, smart, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)
