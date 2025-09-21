import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.common.enum_common.http_request_type import HttpRequestType
from src.common.enum_common.intel_identif_type import IntelligentIdentificationType as II


@allure.suite("Intelligent identification editing tests")
class TestEditWinlogonSettings:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_edit_all_intelligent_identification_info(self, api, db, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/
            3. Validate response
            4. Get all resource info from the DB
            5. Verify that new intelligent identification info were applied

        Expected result:
            1. All intelligent identification info were successfully edited
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.edit_intelligent_identification(
            resource.object_id, resource.intelligent_identification_body
        )
        api.resources.validate_response_reason(response)
        db_string = api.resources.api_utils.get_db_string_from_intelligent_identification_body(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["environment_weight"], db_string)

    def test_delete_all_intelligent_identification_info(self, api, db, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/
            3. Validate response
            3. Send a PATCH request to /api/request/ to delete all info
            4. Validate response
            5. Get all resource info from the DB
            6. Verify that intelligent identification info was removed

        Expected result:
            1. Intelligent identification info was successfully removed
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.edit_intelligent_identification(
            resource.object_id, resource.intelligent_identification_body
        )
        api.resources.validate_response_reason(response)
        response = api.resources.edit_intelligent_identification(resource.object_id, {})
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["environment_weight"], "")

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0.5, -1, "x"])
    def test_edit_intelligent_identification_with_invalid_resource_id(
        self, api, db, resource_id, resource, expected_code=400
    ):
        f"""
        Steps:
            1. Send a PATCH request to /api/request/
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        endpoint = api.resources.endpoints.resources.intel_identif.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_intelligent_identification(
            resource_id, resource.intelligent_identification_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_edit_intelligent_identification_with_non_existing_resource_id(
        self, api, db, resource_id, resource, expected_code=404
    ):
        f"""
        Steps:
            1. Send a PATCH request to /api/request/
            2. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = resource_id
        response = api.resources.edit_intelligent_identification(
            resource_id, resource.intelligent_identification_body, expected_code=expected_code
        )
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "data",
        [
            {"TEST": II.NORMAL, "": II.NORMAL, " ": II.NORMAL},
            {"browser": II.TRUSTED, "BROWSER": II.TRUSTED, "python_enabled": II.TRUSTED},
            {"plugins": II.TRUSTED, "screen_dimension": II.NORMAL, "window_dimension": II.MINIMAL}  # not all settings
        ]
    )
    def test_edit_intelligent_identification_with_invalid_keys(self, api, db, data, expected_code=400):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ with invalid keys
            3. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.intel_identif.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_intelligent_identification(resource_id, data, expected_code=expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "value",
        [
            "TRUST",
            "MIN",
            "MAX",
            "OK",
            "",
            " "
        ]
    )
    def test_edit_intelligent_identification_with_invalid_values(self, api, db, value, resource, expected_code=400):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ with invalid values
            3. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.intel_identif.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_intelligent_identification(
            resource.object_id, resource.intelligent_identification_invalid_body(value), expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "request_type",
        [
            HttpRequestType.PUT,
            HttpRequestType.POST,
            HttpRequestType.GET,
            HttpRequestType.DELETE
        ]
    )
    def test_edit_intelligent_identification_with_unsupported_request_type(
        self, api, db, request_type, resource, expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.intel_identif.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_intelligent_identification(
            resource.object_id, resource.intelligent_identification_body, request_type, expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
