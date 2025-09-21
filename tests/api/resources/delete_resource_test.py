import allure
import pytest


@allure.suite("Delete resource tests")
class TestDeleteResource:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_delete_resource(self, api, db):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a DELETE request to /api/request/ to delete the resource
            3. Validate the response status
            4. Make sure that resource doesn't exist in the DB

        Expected result:
            1. Resource was successfully deleted
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.delete_resource(resource_id)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource_id)
        api.resources.validate_response(db_response, None)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_delete_resource_by_non_existing_id(self, api, db, resource_id, expected_code=404):
        f"""
        Steps:
            1. Send a DELETE request to /api/request/ with non-existing ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        response = api.resources.delete_resource(resource_id, expected_code)
        api.users.validate_response_reason(response, api.users.http_errors.get_error_from_code(expected_code))
