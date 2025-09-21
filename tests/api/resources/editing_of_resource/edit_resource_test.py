import random

import allure
import pytest

from common.enum_common.http_request_type import HttpRequestType
from src.api.responses.base import ErrorResponse
from src.common import string_utils as s
from src.models.resource.resource_model import ResourceModel


@allure.suite("Edit resource tests")
class TestEditResource:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_edit_all_resource_settings(self, api, db, superuser):
        """
        Steps:
            1. Get a random resource in the DB
            2. Send a PATCH request to /api/request/ to edit all available resource settings
            3. Validate response
            4. Get info of edited resource from the DB
            5. Verify the DB response with the API response

        Expected result:
            1. All settings of the resource were successfully edited
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock = random.randint(4, 10)
        resource.enabled, resource.ip_check_enabled = False, True
        db_response_not_edited = db.resources.get_random_resource(json_output=True)[0]
        resource.object_id = db_response_not_edited["id"]
        response = api.resources.edit_resource(resource.object_id, resource.ip_req_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["name"], db_response_not_edited["name"], negative=True)
        api.resources.validate_response(
            db_response["failed_attempts_before_lock"], resource.failed_attempts_before_lock,
        )
        api.resources.validate_response(db_response["ip_check_enabled"], resource.ip_check_enabled)
        api.resources.validate_response(
            db_response["allowed_ips"], db_response_not_edited["allowed_ips"], negative=True
        )
        api.resources.validate_response(db_response["enabled"], resource.enabled)

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_edit_resource_delete_all_settings(self, api, db, resource):
        """
        Steps:
            1. Create a resource with all settings
            2. Send a PATCH request to /api/request/ to delete all available resource settings
            3. Validate response
            4. Get info of edited resource from the DB
            5. Verify the DB response with the API response

        Expected result:
            1. All settings of the resource were successfully deleted
        """
        resource.object_id = api.resources.add_resource(resource.ip_req_body).json()["id"]
        resource.failed_attempts_before_lock, resource.ip_check_enabled, resource.allowed_ips = 3, False, []
        response = api.resources.edit_resource(resource.object_id, resource.ip_req_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            db_response["failed_attempts_before_lock"], resource.failed_attempts_before_lock,
        )
        api.resources.validate_response(db_response["ip_check_enabled"], resource.ip_check_enabled)
        api.resources.validate_response(db_response["allowed_ips"], "")

    @pytest.mark.negative
    def test_edit_resource_with_empty_payload(self, api, db, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit a resource with an empty payload
            2. Validate error response

        Expected result:
            1. Resource cannot be edited with an empty payload
        """
        db_response_not_edited = db.resources.get_random_resource(json_output=True)[0]
        resource_id = db_response_not_edited["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(resource_id, None, expected_code=expected_code, negative=True).json()
        api.resources.validate_error_response(response, expected_response)
        db_response_edited = db.resources.get_all_resource_info_by_id(resource_id, json_output=True)[0]
        api.resources.validate_response(db_response_edited, db_response_not_edited)

    @pytest.mark.regress
    @pytest.mark.negative
    def test_edit_resource_existing_name(
        self,
        api,
        db,
        resource,
        expected_code=400
    ):
        """
        Steps:
            1. Get a random resource in the DB and get its name
            2. Get one more random resource in the DB
            3. Send a PATCH request to /api/request/ to edit resource name and change it to an
               existing one
            4. Validate error response
            5. Verify that edited resource doesn't have name of the first resource in the DB

        Expected result:
            1. Resource cannot be edited to an existing name
        """
        resource_info = db.resources.get_random_resource(json_output=True)[0]
        resource.object_id = db.resources.get_random_resource(exclude_id=resource_info["id"], json_output=True)[0]["id"]
        resource.name = resource_info["name"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.required_api_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["name"], resource_info["name"], negative=True)

    @pytest.mark.parametrize(
        "name",
        [
            f"{s.random_name(4)}_!@#$%^&*()+<>?.,/|`~=",
            f"{s.random_name(1)}",
            f"{s.random_name(30)}",
            f"{s.random_name(4)} ресурс",
            f"  {s.random_name()}  ",  # strips in UI
        ]
    )
    def test_edit_resource_with_valid_name(self, name, api, db, resource):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource name with valid values
            2. Validate response
            3. Verify a resource has been edited in DB
            4. Verify the name of resource in DB

        Expected result:
            1. Resource name was successfully edited with valid values
        """
        resource.name = name
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.edit_resource(resource.object_id, resource.required_api_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["name"], name)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "name",
        [
            "",
            "   ",
            f"{s.random_name(31)}",
            f"{s.random_name(4)}_*",
            f"{s.random_name(4)}_&",
            f"{s.random_name(4)}_^",
            f"{s.random_name(4)}_%"
        ]
    )
    def test_edit_resource_with_invalid_name(self, name, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource name with invalid values
            2. Validate error response
            3. Verify a resource hasn't been edited in DB
            4. Verify the name of resource in DB

        Expected result:
            1. Resource name wasn't edited with invalid values
        """
        resource = ResourceModel(db, api, superuser)
        resource.name = name
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.required_api_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["name"], name, negative=True)

    @pytest.mark.parametrize("attempts", [3, 5, 10])
    def test_edit_resource_with_valid_attempts(self, attempts, api, db, superuser):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with valid attempts
            2. Validate response
            3. Verify a resource has been edited in the DB
            4. Verify the attempts of resource in the DB

        Expected result:
            1. Resource was successfully edited with valid attempts
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock = attempts
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.edit_resource(resource.object_id, resource.required_api_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["failed_attempts_before_lock"], attempts)

    @pytest.mark.negative
    @pytest.mark.parametrize("attempts", [2, 0, -1, 11, "x"])
    def test_edit_resource_with_invalid_attempts(self, attempts, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with invalid attempts
            2. Validate error response
            3. Verify a resource hasn't been edited in DB
            4. Verify the attempts of resource in DB

        Expected result:
            1. Resource wasn't edited with invalid attempts
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock = attempts
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.required_api_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["failed_attempts_before_lock"], attempts, negative=True)

    @pytest.mark.parametrize(
        "ips",
        [
            [],
            ["8.8.8.8", "9.9.9.9"],
            ["127.0.0.1"],
            ["255.255.255.254"],
            ["192.168.0.0/16"],
            ["2F01:DB0:0:322A:0:0:0:22"],
            ["2001:DB8:0:1111::200"],
        ]
    )
    def test_edit_resource_with_valid_ips(self, ips, api, db, superuser):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with valid IPs
            2. Validate response
            3. Verify a resource has been edited in DB
            4. Verify the IPs of resource in DB

        Expected result:
            1. Resource was successfully edited with valid IPs
        """
        resource = ResourceModel(db, api, superuser)
        resource.allowed_ips = ips
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        response = api.resources.edit_resource(resource.object_id, resource.ip_req_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["allowed_ips"].split(","), ips)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "ips",
        [
            ["0.0.0.0"],
            ["255.255.255.255"],
            ["1.1.1"],
            ["1.1.1."],
            ["1.1.1.1.1"],
            ["192.168.0.0/100"],
            ["192.168.0.0:80"],
            ["192.168.0.0?"],
            ["  "],
            ["x"],
            ["25.81.77.99", "25.81.77.99"],
            ["25.81.77.100", "test"],
        ]
    )
    def test_edit_resource_with_invalid_ips(self, ips, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with invalid IPs
            2. Validate error response
            3. Verify a resource hasn't been edited in DB
            4. Verify the IPs of resource in DB

        Expected result:
            1. Resource wasn't edited with invalid IPs
        """
        resource = ResourceModel(db, api, superuser)
        resource.allowed_ips = ips
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.ip_req_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["allowed_ips"].split(","), ips)

    @pytest.mark.negative
    @pytest.mark.parametrize("enabled", ["x", " ", ""])
    def test_edit_resource_with_invalid_enabled(self, enabled, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with invalid enabled option
            2. Validate error response
            3. Verify a resource hasn't been edited in DB
            4. Verify the enabled column of resource in DB

        Expected result:
            1. Resource wasn't edited with invalid enabled option
        """
        resource = ResourceModel(db, api, superuser)
        resource.enabled = enabled
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.required_api_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["enabled"], enabled, negative=True)

    @pytest.mark.negative
    @pytest.mark.parametrize("ip_enabled", ["x", " ", ""])
    def test_edit_resource_with_invalid_ip_enabled(self, ip_enabled, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a PATCH request to /api/request/ to edit resource with invalid IP enabled
               option
            2. Validate error response
            3. Verify a resource hasn't been edited in DB
            4. Verify the ip_enabled column of resource in DB

        Expected result:
            1. Resource wasn't edited with invalid IP enabled option
        """
        resource = ResourceModel(db, api, superuser)
        resource.ip_check_enabled = ip_enabled
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.ip_req_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["ip_check_enabled"], ip_enabled, negative=True)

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
    def test_edit_resource_with_with_unsupported_request_type(
        self, request_type, api, db, superuser, expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        resource = ResourceModel(db, api, superuser)
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.info.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_resource(
            resource.object_id, resource.required_api_body, request_type, expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
