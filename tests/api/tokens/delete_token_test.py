import allure
import pytest


@allure.suite("Token deletion tests")
class TestDeleteToken:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_delete_token(self, api, db):
        """
        Steps:
            1. Get a random token from the DB
            2. Send a DELETE request to /api/request/ to delete the token
            3. Validate the response status
            4. Make sure that token doesn't exist in the DB

        Expected result:
            1. Token was successfully deleted
        """
        token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        response = api.tokens.delete_token(token_id)
        api.tokens.validate_response_reason(response)
        db_response = db.tokens.get_all_token_info_by_id(token_id)
        api.tokens.validate_response(db_response, None)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_delete_token_by_non_existing_id(self, api, db, token_id, expected_code=404):
        f"""
        Steps:
            1. Send a DELETE request to /api/request/ with non-existing ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        response = api.tokens.delete_token(token_id, expected_code)
        api.tokens.validate_response_reason(response, api.tokens.http_errors.get_error_from_code(expected_code))
