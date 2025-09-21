import allure
import pytest

from common.db_to_api_format import tokens_db_to_api_format as _format
from src.api.responses.base import ErrorResponse
from src.api.responses.tokens.tokens import InvalidOtpEnrollmentFinish, SuccessEnrollmentFinish
from src.common import string_utils as s
from src.common.enum_common.pin_format import PinFormat
from src.models.token.tokens.mail_model import MailModel


@allure.suite("Mail token creating tests")
class TestCreateMailToken:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_create_default_mail(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate several fields in DB

        Expected result:
            1. Mail token has been successfully created
        """
        mail = MailModel(db, api, token)
        response = api.tokens.add_mail(mail.enrollment_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(
            (
                db_response["type"],
                db_response["digits"],
                db_response["enabled"],
                db_response["pin"]
            ), (
                _format.token_type_new[mail.token_type],
                mail.digits,
                mail.enabled,
                mail.pin
            )
        )

    @pytest.mark.parametrize(
        "name",
        [
            f"{s.random_name(50)}",
            f"{s.random_name(1)}",
            f"{s.random_name(4)}_!@#$%^&*()+<>?.,/|`~=",
            f"mail {s.random_name(3)} {s.random_name(5)}",
        ]
    )
    def test_create_mail_with_valid_name(self, api, db, name, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate the name in DB

        Expected result:
            1. Mail token has been successfully created with a valid name
        """
        mail = MailModel(db, api, token)
        mail.name = name
        response = api.tokens.add_mail(mail.enrollment_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["name"], name)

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
    def test_create_mail_with_invalid_name(self, api, db, name, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.name = name
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.enrollment_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "email",
        [
            f"{s.random_email('max')}",
            s.random_email(1, "i.co"),
            f"{s.random_name().upper()}@protectimus.com",
            f"test-1_email.lo+{s.random_name(4)}@protectimus.com"
        ]
    )
    def test_create_mail_with_valid_email(self, api, db, email, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate the email in DB

        Expected result:
            1. Mail token has been successfully created with different email
        """
        mail = MailModel(db, api, token)
        mail.serial_number = email
        response = api.tokens.add_mail(mail.enrollment_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(email, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["serial_number"], email)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_mail_with_existing_email(self, api, db, token, expected_code=400):
        """
        Steps:
            1. Get random Mail token from the DB and retrieve its email
            2. Send a POST request to /api/request/ to enroll Mail token creation with the same email "{email}"
            3. Validate error response
            4. Verify there is only one token with email "{email}" in DB

        Expected result:
            1. Mail token cannot be created with an existing email
        """
        mail = MailModel(db, api, token)
        mail.serial_number = db.tokens.get_random_mail(json_output=True)[0]["serial_number"]
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.enrollment_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number)
        api.tokens.validate_response(len(db_response), 1)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "email",
        [
            None,
            "",
            "   ",
            s.random_email(1, "s.co"),
            f"{s.random_email(85, negative=True)}",  # >max
            "name@domain.",
            f"  {s.random_email()}  ",
            "name@domain",
            "name@",
            "name@@domain.com",
            "почта@domain.com",
            "!na%m*e@dom&ain.co",
            "name@domain,com",
            f"{s.random_email(domain='-domain.co')}",
            ".name@domain.com",
            "name.@domain.com",
            "-name@domain.com",
            "name-@domain.com",
            "na me@domain.com",
        ]
    )
    def test_create_mail_with_invalid_email(self, api, db, email, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.serial_number = email
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.enrollment_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    def test_create_mail_invalid_otp(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment with invalid OTP
            2. Validate the error response

        Expected result:
            1. Returns the correct error response about invalid OTP
        """
        mail = MailModel(db, api, token)
        response = api.tokens.add_mail(mail.enrollment_body, mail, mail.s.random_number_with_n_digits())["response"]
        expected_response = InvalidOtpEnrollmentFinish().body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("otp", [12345, 12345678901234567, "x", " ", None])
    def test_create_mail_invalid_otp_format(self, api, db, otp, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment with invalid OTP
            2. Validate the error response

        Expected result:
            1. Returns the correct error response about invalid OTP format
        """
        mail = MailModel(db, api, token)
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.enrollment_body, mail, otp, expected_code)["response"]
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.regress
    def test_create_mail_8otp(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate 'digits' field in the DB

        Expected result:
            1. Mail token has been successfully created
        """
        mail = MailModel(db, api, token)
        mail.digits = 8
        response = api.tokens.add_mail(mail.enrollment_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["digits"], mail.digits)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "length",
        [
            None,
            "",
            " ",
            "x",
            0,
            1,
            5,
            7,
            9
        ]
    )
    def test_create_mail_with_invalid_length(self, api, db, length, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.digits = length
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.enrollment_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "pin, pin_format",
        [
            ("0000", PinFormat.PIN_AFTER_OTP),
            ("9999", PinFormat.PIN_BEFORE_OTP)
        ]
    )
    def test_create_mail_with_valid_pin(self, api, db, pin, pin_format, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate the PIN in DB

        Expected result:
            1. Mail token has been successfully created with a valid PIN
        """
        mail = MailModel(db, api, token)
        mail.pin, mail.pin_format = pin, pin_format
        response = api.tokens.add_mail(mail.pin_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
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
            ("12345", PinFormat.PIN_BEFORE_OTP),
            ("123x", PinFormat.PIN_AFTER_OTP),
            ("    ", PinFormat.PIN_BEFORE_OTP),
            ("1234", None)
        ]
    )
    def test_create_mail_with_invalid_pin(self, api, db, pin, pin_format, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.pin, mail.pin_format = pin, pin_format
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.pin_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.regress
    def test_create_mail_with_user_assignment(self, api, db, token):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the response
            3. Verify a Mail token has been created in DB
            4. Validate that the token has been assigned to the user in the DB

        Expected result:
            1. Mail token has been successfully created and assigned to the user
        """
        mail = MailModel(db, api, token)
        mail.user_id = db.users.get_random_user(json_output=True)[0]["id"]
        response = api.tokens.add_mail(mail.user_body, mail)["response"]
        db_response = db.tokens.get_all_token_info_by_serial(mail.serial_number, json_output=True)[0]
        api.tokens.validate_response(db_response, None, negative=True)
        expected_response = SuccessEnrollmentFinish(token_id=db_response["id"]).body
        api.tokens.validate_response(response, expected_response)
        api.tokens.validate_response(db_response["user_id"], mail.user_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", ["x", -1])
    def test_create_mail_with_user_assignment_negative(self, api, db, user_id, token, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.user_id = user_id
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.user_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 9999999])
    def test_create_mail_with_non_existing_user_assignment(self, api, db, user_id, token, expected_code=404):
        """
        Steps:
            1. Send a POST request to /api/request/ to enroll Mail token creation and
               send a POST request to /api/request/ to finish enrollment
            2. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        mail = MailModel(db, api, token)
        mail.user_id = user_id
        endpoint = api.tokens.endpoints.tokens.enrollment
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.add_mail(mail.user_body, mail, expected_code=expected_code)
        api.tokens.validate_error_response(response, expected_response)
