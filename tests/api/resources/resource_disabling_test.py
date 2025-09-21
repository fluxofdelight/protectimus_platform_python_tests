import allure
import pytest

from common.enum_common.http_request_type import HttpRequestType
from src.api.responses.base import ErrorResponse


@allure.suite("Resource disabling tests")
class TestDisableResource:

    @pytest.mark.regress
    def test_disable_resource(self, api, db):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to block resource
            3. Validate the response status
            4. Make sure resource is blocked in the DB

        Expected result:
            1. Resource was successfully blocked
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.disable_resource(resource_id)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response["enabled"], 0)

    @pytest.mark.regress
    def test_enable_resource(self, api, db):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to disable resource
            3. Validate the response status
            4. Make sure resource is blocked in the DB
            5. Send a POST request to /api/request/ to enable user
            6. Validate the response status
            7. Make sure resource is enabled in the DB

        Expected result:
            1. Resource was successfully enabled
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        block_response = api.resources.disable_resource(resource_id)
        api.resources.validate_response_reason(block_response)
        db_response_disable = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response_disable["enabled"], 0)
        response = api.resources.enable_resource(resource_id)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response["enabled"], db_response_disable["enabled"], negative=True)

    @pytest.mark.negative
    def test_disable_disabled_resource(self, api, db):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to disable resource
            3. Validate the response status
            4. Make sure resource is disabled in the DB
            5. Send a POST request to /api/request/ to disable resource again
            6. Validate the response

        Expected result:
            1. Disabled resource can be disabled again
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.disable_resource(resource_id)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response["enabled"], 0)
        response = api.resources.disable_resource(resource_id)
        api.resources.validate_response_reason(response)

    @pytest.mark.negative
    def test_enable_enabled_resource(self, api, db):
        """
        Steps:
            1. Get a random resource from the DB
            2. Send a POST request to /api/request/ to enable resource
            3. Validate the response status
            4. Make sure resource is enabled in the DB
            5. Send a POST request to /api/request/ to enable resource again
            6. Validate the error response

        Expected result:
            1. Enabled resource can be enabled again
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        enable_response = api.resources.enable_resource(resource_id)
        api.resources.validate_response_reason(enable_response)
        db_response_enable = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response_enable["enabled"], 1)
        response = api.resources.enable_resource(resource_id)
        api.resources.validate_response_reason(response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_disable_resource_by_non_existing_id(self, api, db, resource_id, expected_code=404):
        f"""
        Steps:
            1. Send a POST request to /api/request/ with non-existing ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.resources.endpoints.resources.disable.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.disable_resource(resource_id, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_enable_resource_by_non_existing_id(self, api, db, resource_id, expected_code=404):
        f"""
        Steps:
            1. Send a POST request to /api/request/ with non-existing ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.resources.endpoints.resources.enable.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.enable_resource(resource_id, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.DELETE,
            HttpRequestType.PUT,
            HttpRequestType.PATCH,
            HttpRequestType.GET
        ]
    )
    def test_disable_resource_with_unsupported_request_type(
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
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.disable.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.disable_resource(resource_id, expected_code, request_type).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.DELETE,
            HttpRequestType.PUT,
            HttpRequestType.PATCH,
            HttpRequestType.GET
        ]
    )
    def test_enable_resource_with_unsupported_request_type(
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
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.enable.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.enable_resource(resource_id, expected_code, request_type).json()
        api.resources.validate_error_response(response, expected_response)
