import allure
import pytest

from common.enum_common.http_request_type import HttpRequestType
from src.api.responses.base import ErrorResponse


@allure.suite("Token assigning to the resource tests")
class TestTokenAssigningToResource:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_assign_token_to_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random resource from the DB
            2. Get a random token not assigned to any resource from the DB
            3. Send a POST request to /api/request/ to assign token to the resource
            4. Validate the response status
            5. Make sure the token was assigned to the resource in the DB

        Expected result:
            1. Token was successfully assigned to the resource
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.token_id = db.tokens.get_random_token_not_assigned_to_resource(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.token_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_assignment(db_response, token_id=resource.token_id)

    def test_assign_token_assigned_to_another_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random resource without tokens from the DB
            2. Get a random token assigned to another resource from the DB
            3. Send a POST request to /api/request/ to assign token to the resource
            4. Validate the response status
            5. Make sure the token was assigned to the resource in the DB

        Expected result:
            1. Token was successfully assigned to the resource
        """
        resource.object_id = db.resources.get_random_resource_without_users_and_tokens(json_output=True)[0]["id"]
        resource.token_id = db.tokens.get_random_token_assigned_to_resource(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.token_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_assignment(db_response, token_id=resource.token_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_assign_non_existing_token_to_resource(self, api, db, token_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to assign non-existing token to the resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.token_id = token_id
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(resource.token_binding_body, expected_code=expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_assign_token_to_non_existing_resource(self, api, db, resource_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random token from the DB
            2. Send a POST request to /api/request/ to assign token to non-existing resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        resource.token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(resource.token_binding_body, expected_code=expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    def test_assign_same_token_to_resource(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get a random token assigned to a resource from the DB
            2. Send a POST request to /api/request/ to assign token to the resource it is assigned
            3. Validate the error response

        Expected result:
            1. Same token cannot be assigned to the resource it is already assigned
        """
        token_data = db.tokens.get_random_token_assigned_to_resource(json_output=True)[0]
        resource.token_id, resource.object_id = token_data["id"], token_data["resource_id"]
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(resource.token_binding_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "key",
        [
            "timeFilterId",
            "key",
            "",
            " ",
            None
        ]
    )
    def test_assign_resource_with_invalid_payload(self, api, db, key, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        data = {"resourceId": resource_id, key: 1}
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(data, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.GET,
            HttpRequestType.DELETE,
            HttpRequestType.PATCH,
            HttpRequestType.PUT
        ]
    )
    def test_assign_resource_with_unsupported_request_type(
        self,
        api,
        db,
        request_type,
        resource,
        expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        resource.token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(resource.token_binding_body, expected_code, request_type).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_revoke_token_from_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random token assigned to resource from the DB
            2. Send a POST request to /api/request/ to revoke token from the resource
            3. Validate the response status
            4. Make sure the token was revoked from the resource in the DB

        Expected result:
            1. Token was successfully revoked from the resource
        """
        token_data = db.tokens.get_random_token_assigned_to_resource(json_output=True)[0]
        resource.token_id, resource.object_id = token_data["id"], token_data["resource_id"]
        response = api.resources.revoke_from_resource(resource.token_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_not_assigned(db_response, token_id=resource.token_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_revoke_non_existing_token_from_resource(self, api, db, token_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to revoke non-existing token from the resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.token_id = token_id
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.revoke_from_resource(resource.token_binding_body, expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_revoke_token_from_non_existing_resource(self, api, db, resource_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random token from the DB
            2. Send a POST request to /api/request/ to revoke token from non-existing resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        resource.token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        response = api.resources.revoke_from_resource(resource.token_binding_body, expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    def test_revoke_token_from_resource_that_doesnt_have_this_token(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get a random resource from the DB
            2. Get a random token not assigned to a resource from the DB
            3. Send a POST request to /api/request/ to revoke token from the resource
            4. Validate the error response

        Expected result:
            1. Token cannot be revoked from the resource, if resource doesn't have this token
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.token_id = db.tokens.get_random_token_not_assigned_to_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.auth.revoke
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.revoke_from_resource(resource.token_binding_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
