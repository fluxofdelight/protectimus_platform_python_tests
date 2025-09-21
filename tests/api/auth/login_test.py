import allure
import pytest

from src.api.responses.base import ErrorResponse, InvalidCredentialsResponse
from src.common import string_utils as s
from src.common.enum_common.http_request_type import HttpRequestType
from src.configs.config import ConfigWrapper


@allure.suite("Login tests")
class TestLogin:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_default_login(self, api, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to log in
            2. Validate response reason
            3. Validate that auth_me response does not have 401 status code

        Expected result:
            1. Login was successful
        """
        response = api.auth.login(superuser.api_login_body, set_session=True)
        api.auth.validate_response_reason(response)
        api.auth.auth_me(expected_code=200)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_login_with_invalid_email(self, api, random_superuser, expected_code=401):
        """
        Steps:
            1. Send a POST request to /api/request/ to log in with invalid email
            2. Validate error response

        Expected result:
            1. Login was unsuccessful
        """
        expected_response = InvalidCredentialsResponse().body
        response = api.auth.login(random_superuser.api_login_body, expected_code).json()
        api.auth.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_login_with_invalid_password(self, db, api, superuser, random_superuser, expected_code=401):
        """
        Steps:
            1. Send a POST request to /api/request/ to log in with invalid password
            2. Validate error response

        Expected result:
            1. Login was unsuccessful
        """
        random_superuser.email = superuser.email
        expected_response = InvalidCredentialsResponse().body
        response = api.auth.login(random_superuser.api_login_body, expected_code).json()
        api.auth.validate_response(response, expected_response)

    @pytest.mark.parametrize(
        "data",
        [
            {"email": ConfigWrapper().api.api_login, "password": ConfigWrapper().api.password},
            {"user": ConfigWrapper().api.api_login, "password": ConfigWrapper().api.password},
            {"username": ConfigWrapper().api.api_login, "pass": ConfigWrapper().api.password},
            {"username": ConfigWrapper().api.api_login},
            {"password": ConfigWrapper().api.password},
            {"username": "", "password": ""},
            {"username": "<script>alert('Executing JS')</script>", "password": s.random_password()},
            {"username": s.random_email(), "password": "token'); DROP TABLE tokens;--"},
            " "
        ]
    )
    @pytest.mark.negative
    def test_login_with_invalid_payload(self, api, data, expected_code=401):
        """
        Steps:
            1. Send a POST request to /api/request/ to log in with invalid payload
            2. Validate error response

        Expected result:
            1. Login was unsuccessful
        """
        expected_response = InvalidCredentialsResponse().body
        response = api.auth.login(data, expected_code).json()
        api.auth.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.PUT,
            HttpRequestType.PATCH,
            HttpRequestType.DELETE,
            HttpRequestType.GET
        ]
    )
    def test_login_with_unsupported_request_type(self, api, superuser, request_type, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        endpoint = api.auth.endpoints.auth.login
        expected_response = ErrorResponse(
            error=api.auth.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.auth.api_utils.path_cutter(endpoint)
        ).body
        response = api.auth.login(
            superuser.api_login_body, request_type=request_type, expected_code=expected_code
        ).json()
        api.auth.validate_error_response(response, expected_response)
