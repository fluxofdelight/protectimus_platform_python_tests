import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.resources.resources import SuccessResource
from src.common import string_utils as s
from src.models.resource.resource_model import ResourceModel


@allure.suite("Resource creating tests")
class TestCreateResource:

    def test_create_default_resource(self, api, db, resource):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a default resource
            2. Validate response
            3. Verify a resource has been created in DB

        Expected result:
            1. Resource was successfully created
        """
        response = api.resources.add_resource(resource.required_api_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        expected_response = SuccessResource(
            resource_id=db_response["id"], name=resource.name, creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)

    @pytest.mark.negative
    def test_create_resource_with_empty_payload(self, api, db, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with an empty payload
            2. Validate error response

        Expected result:
            1. Resource cannot be created with an empty payload
        """
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(None, expected_code).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.smoke
    @pytest.mark.regress
    def test_create_resource_with_all_settings(self, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with all available settings
            2. Validate response
            3. Verify a resource has been created in DB
            4. Verify the DB response with the API response

        Expected result:
            1. Resource was successfully created with all settings
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock, resource.enabled = 4, False
        response = api.resources.add_resource(resource.ip_req_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        resource.object_id = db_response["id"]
        api.resources.validate_response(set(response["allowedIps"]), set(resource.allowed_ips))
        expected_response = SuccessResource(
            resource_id=resource.object_id,
            name=resource.name,
            failed_attempts_before_lock=resource.failed_attempts_before_lock,
            ip_check_enabled=resource.ip_check_enabled,
            allowed_ips=response["allowedIps"],
            enabled=resource.enabled,
            creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)
        api.resources.validate_response(
            (
                db_response["name"],
                db_response["failed_attempts_before_lock"],
                db_response["ip_check_enabled"],
                db_response["allowed_ips"].split(","),
                db_response["enabled"],
                db_response["creator_name"],
                db_response["creator_id"]
            ), (
                resource.name,
                resource.failed_attempts_before_lock,
                resource.ip_check_enabled,
                response["allowedIps"],
                resource.enabled,
                resource.parent.email,
                resource.parent.object_id
            )
        )

    @pytest.mark.regress
    @pytest.mark.negative
    def test_create_resource_with_existing_name(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get random resource from the DB and retrieve its name
            2. Send a POST request to /api/request/ to create a resource with an existing name "{name}"
            3. Validate error response
            4. Verify there is only one resource with name "{name}" in DB

        Expected result:
            1. Resource cannot be created with an existing name
        """
        resource.name = db.resources.get_random_resource(json_output=True)[0]["name"]
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(resource.required_api_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name)
        api.resources.validate_response(len(db_response), 1)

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
    def test_create_resource_with_valid_name(self, name, api, db, resource):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with valid name
            2. Validate response
            3. Verify a resource has been created in DB
            4. Verify the name of resource in DB

        Expected result:
            1. Resource was successfully created with valid name
        """
        resource.name = name
        response = api.resources.add_resource(resource.required_api_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        expected_response = SuccessResource(
            resource_id=db_response["id"], name=name, creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "name",
        [
            None,
            "",
            "   ",
            f"{s.random_name(31)}",
        ]
    )
    def test_create_resource_with_invalid_name(self, name, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with invalid name
            2. Validate response
            3. Verify a resource hasn't been created in DB

        Expected result:
            1. Resource wasn't created with invalid name
        """
        resource = ResourceModel(db, api, superuser)
        resource.name = name
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(resource.required_api_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_resource_name(name)
        api.resources.validate_response(db_response, None)

    @pytest.mark.parametrize("attempts", [3, 5, 10])
    def test_create_resource_with_valid_attempts(self, attempts, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with valid attempts
            2. Validate response
            3. Verify a resource has been created in DB
            4. Verify the attempts of resource in DB

        Expected result:
            1. Resource was successfully created with valid attempts
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock = attempts
        response = api.resources.add_resource(resource.required_api_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        expected_response = SuccessResource(
            resource_id=db_response["id"],
            name=resource.name,
            failed_attempts_before_lock=attempts,
            creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)
        api.resources.validate_response(db_response["failed_attempts_before_lock"], attempts)

    @pytest.mark.negative
    @pytest.mark.parametrize("attempts", [2, 0, -1, 11, "x"])
    def test_create_resource_with_invalid_attempts(self, attempts, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with invalid attempts
            2. Validate response
            3. Verify a resource hasn't been created in DB

        Expected result:
            1. Resource wasn't created with invalid attempts
        """
        resource = ResourceModel(db, api, superuser)
        resource.failed_attempts_before_lock = attempts
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(resource.required_api_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name)
        api.resources.validate_response(db_response, None)

    @pytest.mark.parametrize(
        "ips",
        [
            ["8.8.8.8", "9.9.9.9"],
            ["192.168.1.1"],
            ["127.0.0.1"],
            ["255.255.255.254"],
            ["192.168.0.0/16"],
            ["2F01:DB0:0:322A:0:0:0:22"],
            ["2001:DB8:0:1111::200"],
        ]
    )
    def test_create_resource_with_valid_ips(self, ips, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with valid IPs
            2. Validate response
            3. Verify a resource has been created in DB
            4. Verify the IPs of resource in DB

        Expected result:
            1. Resource was successfully created with valid IPs
        """
        resource = ResourceModel(db, api, superuser)
        resource.allowed_ips, resource.ip_check_enabled = ips, True
        response = api.resources.add_resource(resource.ip_req_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        api.resources.validate_response(set(response["allowedIps"]), set(resource.allowed_ips))
        expected_response = SuccessResource(
            resource_id=db_response["id"],
            name=resource.name,
            ip_check_enabled=resource.ip_check_enabled,
            allowed_ips=response["allowedIps"],
            creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)
        api.resources.validate_response(db_response["allowed_ips"].split(","), response["allowedIps"])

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
    def test_create_resource_with_invalid_ips(self, ips, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with invalid IPs
            2. Validate response
            3. Verify a resource hasn't been created in DB

        Expected result:
            1. Resource wasn't created with invalid IPs
        """
        resource = ResourceModel(db, api, superuser)
        resource.allowed_ips, resource.ip_check_enabled = ips, True
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(resource.ip_req_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name)
        api.resources.validate_response(db_response, None)

    def test_create_resource_with_ips_and_ip_check_disabled(self, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource with ips and IP check disabled
            2. Validate response
            3. Verify a resource has been created in DB
            4. Verify the IPs nd IP check of resource in DB

        Expected result:
            1. Resource was successfully created with valid IPs and disabled IP check
        """
        resource = ResourceModel(db, api, superuser)
        response = api.resources.add_resource(resource.ip_req_body).json()
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name, json_output=True)[0]
        api.resources.validate_response(db_response, None, negative=True)
        api.resources.validate_response(set(response["allowedIps"]), set(resource.allowed_ips))
        expected_response = SuccessResource(
            resource_id=db_response["id"],
            name=resource.name,
            ip_check_enabled=resource.ip_check_enabled,
            allowed_ips=response["allowedIps"],
            creator_name=db_response["creator_name"]
        ).body
        api.resources.validate_response(response, expected_response)
        api.resources.validate_response(db_response["allowed_ips"].split(","), response["allowedIps"])
        api.resources.validate_response(db_response["ip_check_enabled"], resource.ip_check_enabled)

    @pytest.mark.negative
    def test_create_resource_without_ips_and_ip_check_enabled(self, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a resource without IPs and IP check enabled
            2. Validate error response
            3. Verify a resource hasn't been created in DB

        Expected result:
            1. Resource wasn't created without IPs and with IP check enabled
        """
        resource = ResourceModel(db, api, superuser)
        resource.ip_check_enabled, resource.allowed_ips = True, None
        endpoint = api.resources.endpoints.resources.default
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.add_resource(resource.ip_req_body, expected_code).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_resource_name(resource.name)
        api.resources.validate_response(db_response, None)
