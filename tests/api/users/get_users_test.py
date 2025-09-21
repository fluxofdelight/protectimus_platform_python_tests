import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.users.users import SuccessUser
from src.common.db_to_api_format import users_db_to_api_format as f
from src.common.enum_common.http_request_type import HttpRequestType


@allure.suite("Get users tests")
class TestGetUsers:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_all_users_and_verify_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get all users
            2. Get quantity of users from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get all users API request returns all users
        """
        response = api.users.get_users().json()
        users_num_db = db.users.get_number_of_users()
        api.users.validate_response(len(response), int(users_num_db))

    def test_verify_users_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get users quantity
            2. Get quantity of users from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get users quantity API request returns a correct number of users
        """
        response = api.users.get_users_quantity().json()
        users_num_db = db.users.get_number_of_users()
        api.users.validate_response(int(response), int(users_num_db))

    def test_get_random_user_from_all_users_list(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get all users
            2. Get ID of random user in the DB
            3. Make sure that a user with such ID exists in the API response

        Expected result:
            1. Random user from the DB exists in the API response
        """
        response = api.users.get_users().json()
        user_id = db.users.get_random_user(json_output=True)[0]["id"]
        for _user in response:
            if _user["id"] == user_id:
                return True
        raise Exception(f"FAILED\nUser with ID '{user_id}' is not found in the API response")

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.DELETE, HttpRequestType.PUT, HttpRequestType.PATCH])
    def test_get_all_users_with_unsupported_request_type(
        self,
        api,
        request_type,
        expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.get_users(expected_code=expected_code, request_type=request_type).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.POST,
            HttpRequestType.DELETE,
            HttpRequestType.PUT,
            HttpRequestType.PATCH
        ]
    )
    def test_get_users_quantity_with_unsupported_request_type(
        self,
        api,
        request_type,
        expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        endpoint = api.users.endpoints.users.total
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.get_users_quantity(expected_code=expected_code, request_type=request_type).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_and_verify_user_by_id(self, api, db):
        """
        Steps:
            1. Get ID of random user in the DB
            2. Get user info by ID from the DB
            3. Send an GET request to /api/request/
            4. Validate response

        Expected result:
            1. Returns the correct user
        """
        db_response = db.users.get_random_user(json_output=True)[0]
        response = api.users.get_user_by_id(db_response["id"]).json()
        expected_response = SuccessUser(
            user_id=db_response["id"],
            login=db_response["login"],
            alias=db_response["alias"],
            email=db_response["email"],
            phone=db_response["phone_number"],
            first_name=db_response["first_name"],
            last_name=db_response["second_name"],
            password="************" if db_response["password"] else None,
            block=f.get_api_block_type(db_response["block"]),
            block_time=db_response["block_time"],
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 99999999])
    def test_get_user_by_non_existing_id(self, api, db, user_id, expected_code=404):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with non-existing ID
            2. Validate response

        Expected result:
            1. Returns an empty response
        """
        response = api.users.get_user_by_id(user_id, expected_code)
        api.users.validate_response_reason(response, api.users.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0.5, -1, "x"])
    def test_get_user_by_negative_id(self, api, db, user_id, expected_code=400):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with negative ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.users.endpoints.users.by_id.format(user_id=user_id)
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.get_user_by_id(user_id=user_id, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.PATCH, HttpRequestType.POST])
    def test_get_user_by_id_with_unsupported_request_type(
        self,
        api,
        db,
        request_type,
        expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        user_id = db.users.get_random_user(json_output=True)[0]["id"]
        endpoint = api.users.endpoints.users.by_id.format(user_id=user_id)
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.get_user_by_id(
            user_id=user_id, expected_code=expected_code, request_type=request_type
        ).json()
        api.users.validate_error_response(response, expected_response)
