from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import allure
import pytest

from common.db_to_api_format import tokens_db_to_api_format as _format
from src.api.responses.base import ErrorResponse
from src.api.responses.tokens.tokens import SuccessToken
from src.common.enum_common.http_request_type import HttpRequestType


@allure.suite("Get tokens tests")
class TestGetTokens:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_all_tokens_and_verify_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get all tokens
            2. Get quantity of tokens from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get all tokens API request returns all tokens
        """
        response = api.tokens.get_tokens().json()
        tokens_num_db = db.tokens.get_number_of_tokens()
        api.tokens.validate_response(len(response), int(tokens_num_db))

    @pytest.mark.regress
    def test_verify_tokens_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get tokens quantity
            2. Get quantity of tokens from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get tokens quantity API request returns a correct number of tokens
        """
        response = api.tokens.get_tokens_quantity().json()
        tokens_num_db = db.tokens.get_number_of_tokens()
        api.tokens.validate_response(int(response), int(tokens_num_db))

    def test_get_random_token_from_all_tokens_list(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get all tokens
            2. Get ID of random token in the DB
            3. Make sure that a token with such ID exists in the API response

        Expected result:
            1. Random token from the DB exists in the API response
        """
        response = api.tokens.get_tokens().json()
        token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        for _token in response:
            if _token["id"] == token_id:
                return True
        raise Exception(f"FAILED\nToken with ID '{token_id}' wasn't found in the API response")

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.DELETE, HttpRequestType.PUT, HttpRequestType.PATCH])
    def test_get_all_tokens_with_unsupported_request_type(self, api, db, request_type, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /tokens
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        endpoint = api.tokens.endpoints.tokens.default
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.get_tokens(expected_code=expected_code, request_type=request_type).json()
        api.tokens.validate_error_response(response, expected_response)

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
    def test_get_tokens_quantity_with_unsupported_request_type(self, api, db, request_type, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        endpoint = api.tokens.endpoints.tokens.total
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.get_tokens_quantity(expected_code=405, request_type=request_type).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_and_verify_token_by_id(self, api, db):
        """
        Steps:
            1. Get ID of random token in the DB
            2. Get token info by ID from the DB
            3. Send an GET request to /api/request/
            4. Validate response

        Expected result:
            1. Returns the correct token
        """
        token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        db_response = db.tokens.get_all_token_info_by_id(token_id, json_output=True)[0]
        response = api.tokens.get_token_by_id(token_id).json()
        disabled_until = db_response["disabled_until"].astimezone(timezone.utc) \
            if db_response["disabled_until"] else None
        expected_response = SuccessToken(
            token_id=token_id,
            name=db_response["name"],
            type=_format.get_api_token_type(db_response["type"]),
            serial_number=db_response["serial_number"],
            creation_date=db_response["created"]
            .replace(tzinfo=ZoneInfo("Greenwich"))
            .isoformat(timespec="milliseconds"),
            digits=db_response["digits"],
            block=_format.get_api_block_type(db_response["block"]),
            block_time=db_response["block_time"],
            enabled=db_response["enabled"] if not disabled_until else
            (True if disabled_until < datetime.now(timezone.utc) else False),
            disabled_until=db_response["disabled_until"] if not disabled_until else
            (None if disabled_until < datetime.now(timezone.utc)
             else disabled_until.isoformat(timespec="milliseconds")),
            user_id=db_response["user_id"],
            creator_name=db_response["creator_name"],
            creator_id=db_response["creator_id"],
            client_id=db_response["client_id"],
        ).body
        api.tokens.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0, 99999999])
    def test_get_token_by_non_existing_id(self, api, token_id, expected_code=404):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with non-existing ID
            2. Validate response

        Expected result:
            1. Returns an empty response
        """
        response = api.tokens.get_token_by_id(token_id, expected_code)
        api.tokens.validate_response_reason(response, api.tokens.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("token_id", [0.5, "x", -1])
    def test_get_token_by_invalid_id(self, api, token_id, expected_code=400):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with negative ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.tokens.endpoints.tokens.by_id.format(token_id=token_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.get_token_by_id(token_id=token_id, expected_code=expected_code).json()
        api.tokens.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.PATCH, HttpRequestType.POST, HttpRequestType.PUT])
    def test_get_token_by_id_with_unsupported_request_type(self, api, db, request_type, expected_code=405):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        token_id = db.tokens.get_random_token(json_output=True)[0]["id"]
        endpoint = api.tokens.endpoints.tokens.by_id.format(token_id=token_id)
        expected_response = ErrorResponse(
            error=api.tokens.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.tokens.api_utils.path_cutter(endpoint)
        ).body
        response = api.tokens.get_token_by_id(token_id=token_id, expected_code=405, request_type=request_type).json()
        api.tokens.validate_error_response(response, expected_response)
