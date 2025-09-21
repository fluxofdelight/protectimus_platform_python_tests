import allure
import pytest


@allure.suite("Delete user tests")
class TestDeleteUser:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_delete_user(self, api, db):
        """
        Steps:
            1. Get a random user from the DB
            2. Send a DELETE request to /api/request/ to delete the user
            3. Validate the response status
            4. Make sure that user doesn't exist in the DB

        Expected result:
            1. User was successfully deleted
        """
        user_id = db.users.get_random_user(json_output=True)[0]["id"]
        response = api.users.delete_user(user_id)
        api.users.validate_response_reason(response)
        db_response = db.users.get_all_user_info_by_id(user_id)
        api.users.validate_response(db_response, None)

    @pytest.mark.negative
    @pytest.mark.parametrize("user_id", [0, 99999999])
    def test_delete_user_by_non_existing_id(self, api, db, user_id, expected_code=404):
        f"""
        Steps:
            1. Send a DELETE request to /api/request/ with non-existing ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        response = api.users.delete_user(user_id, expected_code)
        api.users.validate_response_reason(response, api.users.http_errors.get_error_from_code(expected_code))
