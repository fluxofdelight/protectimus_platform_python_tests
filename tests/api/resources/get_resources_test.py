import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.resources.resources import SuccessResource
from src.common.enum_common.http_request_type import HttpRequestType


@allure.suite("Get resources tests")
class TestGetResources:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_all_resources_and_verify_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get all resources
            2. Get quantity of resources from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get all resources API request returns all resources
        """
        response = api.resources.get_resources().json()
        resources_num_db = db.resources.get_number_of_resources()
        api.resources.validate_response(len(response), int(resources_num_db))

    @pytest.mark.regress
    def test_verify_resources_quantity(self, api, db):
        """
        Steps:
            1. Send a GET request to /api/request/ to get resources quantity
            2. Get quantity of resources from the DB
            3. Make sure that quantity is the same both in API and DB responses

        Expected result:
            1. Get resources quantity API request returns a correct number of resources
        """
        response = api.resources.get_resources_quantity().json()
        resources_num_db = db.resources.get_number_of_resources()
        api.resources.validate_response(int(response), int(resources_num_db))

    def test_get_random_resource_from_all_resources_list(self, api, db):
        """
        Steps:
            1. Send a GET request to /resources to get all resources
            2. Get ID of random resource in the DB
            3. Make sure that a resource with such ID exists in the API response

        Expected result:
            1. Random resource from the DB exists in the API response
        """
        response = api.resources.get_resources().json()
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        for _resource in response:
            if _resource["id"] == resource_id:
                return
        raise Exception(f"FAILED\nResource with ID '{resource_id}' is not found in the API response")

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.DELETE, HttpRequestType.PUT, HttpRequestType.PATCH])
    def test_get_all_resources_with_unsupported_request_type(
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
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.get_resources(expected_code=expected_code, request_type=request_type).json()
        api.resources.validate_error_response(response, expected_response)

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
    def test_get_resources_quantity_with_unsupported_request_type(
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
        endpoint = api.resources.endpoints.resources.total
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.get_resources_quantity(expected_code=expected_code, request_type=request_type).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_get_and_verify_resource_by_id(self, api, db):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Get resource info by ID from the DB
            3. Send an GET request to /api/request/
            4. Validate response

        Expected result:
            1. Returns the correct resource
        """
        db_response = db.resources.get_random_resource(json_output=True)[0]
        response = api.resources.get_resource_by_id(db_response["id"]).json()
        expected_response = SuccessResource(
            resource_id=db_response["id"],
            name=db_response["name"],
            allowed_ips=db_response["ips"].split(",") if db_response["ips"] else [],
            enabled=db_response["enabled"],
            failed_attempts_before_lock=db_response["failed_attempts"],
            ip_check_enabled=db_response["ip_check"],
            creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_get_resource_by_non_existing_id(self, api, db, resource_id, expected_code=404):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with non-existing ID
            2. Validate response

        Expected result:
            1. Returns an empty response
        """
        response = api.resources.get_resource_by_id(resource_id, expected_code)
        api.users.validate_response_reason(response, api.users.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0.5, -1, "x"])
    def test_get_resource_by_negative_id(self, api, db, resource_id, expected_code=400):
        f"""
        Steps:
            1. Send a GET request to /api/request/ with negative ID
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.resources.endpoints.resources.by_id.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.get_resource_by_id(resource_id=resource_id, expected_code=expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("request_type", [HttpRequestType.PATCH, HttpRequestType.POST])
    def test_get_resource_by_id_with_unsupported_request_type(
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
        endpoint = api.resources.endpoints.resources.by_id.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.get_resource_by_id(
            resource_id=resource_id, expected_code=expected_code, request_type=request_type
        ).json()
        api.resources.validate_error_response(response, expected_response)
