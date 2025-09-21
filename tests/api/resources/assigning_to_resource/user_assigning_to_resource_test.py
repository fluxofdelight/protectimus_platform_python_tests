import allure
import pytest

from src.api.responses.base import ErrorResponse


@allure.suite("User assigning to the resource tests")
class TestUserAssigningToResource:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_assign_user_to_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random resource from the DB
            2. Get a random user not assigned to any resource from the DB
            3. Send a POST request to /api/request/ to assign user to the resource
            4. Validate the response status
            5. Make sure the user was assigned to the resource in the DB

        Expected result:
            1. User was successfully assigned to the resource
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.user_id = db.users.get_random_user_not_assigned_to_resource(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.user_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_assignment(db_response, user_id=resource.user_id)

    def test_assign_user_assigned_to_another_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random resource without users from the DB
            2. Get a random user assigned to another resource from the DB
            3. Send a POST request to /api/request/ to assign user to the resource
            4. Validate the response status
            5. Make sure the user was assigned to the resource in the DB

        Expected result:
            1. User was successfully assigned to the resource
        """
        resource.object_id = db.resources.get_random_resource_without_users_and_tokens(json_output=True)[0]["id"]
        resource.user_id = db.users.get_random_user_assigned_to_resource(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.user_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_assignment(db_response, user_id=resource.user_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 99999999])
    def test_assign_non_existing_user_to_resource(self, api, db, user_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to assign non-existing user to the resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.user_id = user_id
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.user_binding_body, expected_code=expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_assign_user_to_non_existing_resource(self, api, db, resource_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random user from the DB
            2. Send a POST request to /api/request/ to assign user to non-existing resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        resource.user_id = db.users.get_random_user(json_output=True)[0]["id"]
        response = api.resources.assign_to_resource(resource.user_binding_body, expected_code=expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    def test_assign_same_user_to_resource(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get a random user assigned to a resource from the DB
            2. Send a POST request to /api/request/ to assign user to the resource it is assigned
            3. Validate the error response

        Expected result:
            1. Same user cannot be assigned to the resource it is already assigned
        """
        user_data = db.users.get_random_user_assigned_to_resource(json_output=True)[0]
        resource.user_id, resource.object_id = user_data["id"], user_data["resource_id"]
        endpoint = api.resources.endpoints.auth.batch
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.assign_to_resource(resource.user_binding_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_revoke_user_from_resource(self, api, db, resource):
        """
        Steps:
            1. Get a random user assigned to resource from the DB
            2. Send a POST request to /api/request/ to revoke user from the resource
            3. Validate the response status
            4. Make sure the user was revoked from the resource in the DB

        Expected result:
            1. User was successfully revoked from the resource
        """
        user_data = db.users.get_random_user_assigned_to_resource(json_output=True)[0]
        resource.user_id, resource.object_id = user_data["id"], user_data["resource_id"]
        response = api.resources.revoke_from_resource(resource.user_binding_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_user_resource_token_info_by_id(resource.object_id, json_output=True)
        db.resources.verify_user_token_not_assigned(db_response, user_id=resource.user_id)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 99999999])
    def test_revoke_non_existing_user_from_resource(self, api, db, user_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to revoke non-existing user from the resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.user_id = user_id
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.revoke_from_resource(resource.user_binding_body, expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_revoke_user_from_non_existing_resource(self, api, db, resource_id, resource, expected_code=404):
        """
        Steps:
            1. Get a random user from the DB
            2. Send a POST request to /api/request/ to revoke user from non-existing resource
            3. Validate the error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        resource.user_id = db.users.get_random_user(json_output=True)[0]["id"]
        response = api.resources.revoke_from_resource(resource.user_binding_body, expected_code)
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    def test_revoke_user_from_resource_that_doesnt_have_this_user(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get a random resource from the DB
            2. Get a random user not assigned to a resource from the DB
            3. Send a POST request to /api/request/ to revoke user from the resource
            4. Validate the error response

        Expected result:
            1. User cannot be revoked from the resource, if resource doesn't have this user
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.user_id = db.users.get_random_user_not_assigned_to_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.auth.revoke
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.revoke_from_resource(resource.user_binding_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
