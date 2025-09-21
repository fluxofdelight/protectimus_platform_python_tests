import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.common import string_utils as s
from src.common.db_to_api_format import resources_db_to_api_format as f
from src.common.db_to_api_format import tokens_db_to_api_format as t
from src.common.enum_common.http_request_type import HttpRequestType
from src.common.enum_common.token_type import SoftwareTokens
from src.models.resource.resource_model import ResourceModel


@allure.suite("Winlogon settings editing tests")
class TestEditWinlogonSettings:

    @pytest.mark.regress
    @pytest.mark.smoke
    def test_edit_all_winlogon_settings(self, api, db, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit all Winlogon settings
            3. Validate response
            4. Get all resource info from the DB
            5. Verify that new Winlogon settings were applied

        Expected result:
            1. All Winlogon settings were successfully edited
        """
        resource.winlogon_token_type = SoftwareTokens.SMS
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.local_winlogon_settings = resource.get_local_winlogon_settings(
            local_user_auto=True,
            local_single=True,
            local_token_auto=True
        )
        resource.rdp_winlogon_settings = resource.get_rdp_winlogon_settings(
            rdp_user_auto=True,
            rdp_single=True,
            rdp_token_auto=True,
            rdp_ip_access=True
        )
        response = api.resources.edit_winlogon_settings(resource.object_id, resource.winlogon_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            set(db_response["allowed_rdp_ips"].split(",")), set(resource.winlogon_allowed_ips)
        )
        api.resources.validate_response(
            db_response["winlogon_token_type"], str(t.token_type_new[resource.winlogon_token_type])
        )
        api.resources.validate_response(
            set(db_response["rdp_settings"].split(",")),
            f.get_winlogon_settings_db_string(resource.rdp_winlogon_settings, _set=True)
        )
        api.resources.validate_response(
            set(db_response["winlogon_settings"].split(",")),
            f.get_winlogon_settings_db_string(resource.local_winlogon_settings, _set=True)
        )

    @pytest.mark.regress
    def test_edit_winlogon_settings_with_unreg_user_access(self, api, db, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate response
            4. Get all resource info from the DB
            5. Verify that new Winlogon settings were applied

        Expected result:
            1. All Winlogon settings were successfully edited
        """
        resource.winlogon_token_type = SoftwareTokens.MAIL
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.local_winlogon_settings = resource.get_local_winlogon_settings(local_unreg_user=True)
        resource.rdp_winlogon_settings = resource.get_rdp_winlogon_settings(rdp_unreg_user=True)
        response = api.resources.edit_winlogon_settings(resource.object_id, resource.winlogon_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            db_response["winlogon_token_type"], str(t.token_type_new[resource.winlogon_token_type])
        )
        api.resources.validate_response(
            set(db_response["rdp_settings"].split(",")),
            f.get_winlogon_settings_db_string(resource.rdp_winlogon_settings, _set=True)
        )
        api.resources.validate_response(
            set(db_response["winlogon_settings"].split(",")),
            f.get_winlogon_settings_db_string(resource.local_winlogon_settings, _set=True)
        )

    def test_delete_all_winlogon_settings(self, api, db, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to add all Winlogon settings
            3. Validate response
            3. Send a PATCH request to /api/request/ to remove all Winlogon settings
            4. Validate response
            5. Get all resource info from the DB
            6. Verify that all Winlogon settings were removed

        Expected result:
            1. All Winlogon settings were successfully removed
        """
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.winlogon_allowed_ips = s.random_ip(7)
        resource.local_winlogon_settings = resource.get_local_winlogon_settings(
            local_user_auto=True,
            local_single=True,
            local_token_auto=True
        )
        resource.rdp_winlogon_settings = resource.get_rdp_winlogon_settings(
            rdp_user_auto=True,
            rdp_single=True,
            rdp_token_auto=True,
            rdp_ip_access=True
        )
        response = api.resources.edit_winlogon_settings(resource.object_id, resource.winlogon_body)
        api.resources.validate_response_reason(response)
        resource.local_winlogon_settings = resource.rdp_winlogon_settings = resource.winlogon_allowed_ips = []
        response = api.resources.edit_winlogon_settings(resource.object_id, resource.winlogon_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(db_response["allowed_rdp_ips"], "")
        api.resources.validate_response(db_response["rdp_settings"], "")
        api.resources.validate_response(db_response["winlogon_settings"], "")

    @pytest.mark.parametrize(
        "ips",
        [
            ["8.8.8.8", "9.9.9.9"],
            ["192.168.1.1"],
            ["127.0.0.1"],
            ["255.255.255.254"],
            ["192.168.0.0/16"],
            ["2F01:DB0:0:322A:0:0:0:22"],
            ["2001:DB8:0:1111::200"]
        ]
    )
    def test_verify_winlogon_ips_settings_valid(self, api, db, ips, resource):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon IPs settings
            3. Validate response status
            4. Get all resource info from the DB
            5. Verify that new Winlogon settings were applied

        Expected result:
            1. Winlogon IPs settings were successfully edited
        """
        resource.winlogon_allowed_ips = ips
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        resource.rdp_winlogon_settings = resource.get_rdp_winlogon_settings(rdp_ip_access=True)
        response = api.resources.edit_winlogon_settings(resource.object_id, resource.winlogon_body)
        api.resources.validate_response_reason(response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            set(db_response["allowed_rdp_ips"].split(",")), set(resource.winlogon_allowed_ips)
        )

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "token_type",
        [i for i in list(t.token_type_new.keys())
         if i not in (SoftwareTokens.SMART, SoftwareTokens.MAIL, SoftwareTokens.SMS)]
    )
    def test_edit_winlogon_settings_with_invalid_token_type(self, api, db, token_type, superuser, expected_code=400):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate error response
            4. Get all resource info from the DB
            5. Verify that Winlogon settings weren't edited with invalid token type

        Expected result:
            1. Winlogon settings cannot be edited with invalid token type
        """
        resource = ResourceModel(db, api, superuser)
        resource.winlogon_token_type = token_type
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.winlogon.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_winlogon_settings(
            resource.object_id, resource.winlogon_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            db_response["winlogon_token_type"], str(t.token_type_new[token_type]), negative=True
        )

    @pytest.mark.negative
    def test_edit_winlogon_settings_without_token_type(self, api, db, resource, expected_code=400):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate error response
            4. Get all resource info from the DB
            5. Verify that Winlogon settings weren't edited with empty token type

        Expected result:
            1. Winlogon settings cannot be edited with empty token type
        """
        resource.winlogon_token_type = None
        resource.object_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.winlogon.format(resource_id=resource.object_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_winlogon_settings(
            resource.object_id, resource.winlogon_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
        db_response = db.resources.get_all_resource_info_by_id(resource.object_id, json_output=True)[0]
        api.resources.validate_response(
            db_response["winlogon_token_type"], resource.winlogon_token_type, negative=True
        )

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0.5, -1, "x"])
    def test_edit_winlogon_settings_with_invalid_resource_id(self, api, db, resource_id, resource, expected_code=400):
        f"""
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        endpoint = api.resources.endpoints.resources.winlogon.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_winlogon_settings(
            resource_id, resource.winlogon_body, expected_code=expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize("resource_id", [0, 99999999])
    def test_edit_winlogon_settings_with_non_existing_resource_id(
        self, api, db, resource_id, resource, expected_code=404
    ):
        f"""
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        response = api.resources.edit_winlogon_settings(
            resource_id, resource.winlogon_body, expected_code=expected_code
        )
        api.resources.validate_response_reason(response, api.resources.http_errors.get_error_from_code(expected_code))

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "data",
        [
            {"RDP": "APPLY_2FA"},
            {"LOCAL": "APPLY_2FA"},
            {"allowedIps": "1.1.1.1"},
            {"tokenType": "SMS"}
        ]
    )
    def test_edit_winlogon_settings_with_invalid_payload(self, api, db, data, expected_code=400):
        """
        Steps:
            1. Get ID of random resource in the DB
            2. Send a PATCH request to /api/request/ to edit Winlogon settings
            3. Validate error response

        Expected result:
            1. Returns the correct error response
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.winlogon.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_winlogon_settings(resource_id, data, expected_code=expected_code).json()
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
    def test_edit_winlogon_settings_with_unsupported_request_type(
        self, api, db, request_type, resource, expected_code=405
    ):
        f"""
        Steps:
            1. Send a {request_type} request to /api/request/
            2. Validate error response

        Expected result:
            1. {request_type} request type is unsupported
        """
        resource_id = db.resources.get_random_resource(json_output=True)[0]["id"]
        endpoint = api.resources.endpoints.resources.winlogon.format(resource_id=resource_id)
        expected_response = ErrorResponse(
            error=api.resources.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.resources.api_utils.path_cutter(endpoint)
        ).body
        response = api.resources.edit_winlogon_settings(
            resource_id, resource.winlogon_body, request_type, expected_code
        ).json()
        api.resources.validate_error_response(response, expected_response)
