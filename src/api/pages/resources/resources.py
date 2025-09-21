from typing import Optional

import allure
from requests import Session

from src.api.pages.auth.auth import Auth
from src.api.pages.base_api import BaseAPI
from src.configs.config import ConfigWrapper


class Resources(BaseAPI):

    def __init__(self, session: Optional[Session], config):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        self.auth = Auth(self.session, self.config)
        super().__init__(self.session, self.config)

    @allure.step("Send a GET request to /api/request")
    def get_resources(self, response_size=1000, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.resources.default,
            request_type or self.requests_type.GET,
            params=f"size={response_size}",
            expected_code=expected_code
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def get_resources_quantity(self, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.resources.total, request_type or self.requests_type.GET, expected_code=expected_code
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def get_resource_by_id(self, resource_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.resources.by_id.format(resource_id=resource_id),
            request_type or self.requests_type.GET,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a POST request to /api/request to create a resource")
    def add_resource(self, request_body, expected_code=200):
        response = self.make_request(
            self.endpoints.resources.default, self.requests_type.POST, json=request_body, expected_code=expected_code
        )
        return response

    @allure.step("Send an API request to /api/request")
    def assign_to_resource(self, request_body, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.auth.batch,
            request_type or self.requests_type.POST,
            json=[request_body],
            expected_code=expected_code
        )
        return response

    def revoke_from_resource(self, request_body, expected_code=200):
        response = self.auth.revoke(request_body, expected_code)
        return response

    @allure.step("Send a PATCH request to /api/request to edit a resource")
    def edit_resource(self, resource_id, request_body, request_type=None, expected_code=200, negative=False):
        if negative:
            data = request_body
        else:
            data = self.get_resource_by_id(resource_id).json()
            data = {**data, **request_body}
        response = self.make_request(
            self.endpoints.resources.info.format(resource_id=resource_id),
            request_type or self.requests_type.PATCH,
            json=data,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a DELETE request to /api/request")
    def delete_resource(self, resource_id, expected_code=200):
        response = self.make_request(
            self.endpoints.resources.by_id.format(resource_id=resource_id),
            self.requests_type.DELETE,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a POST request to /api/request")
    def disable_resource(self, resource_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.resources.disable.format(resource_id=resource_id),
            request_type or self.requests_type.POST,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a POST request to /api/request")
    def enable_resource(self, resource_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.resources.enable.format(resource_id=resource_id),
            request_type or self.requests_type.POST,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a PATCH request to /api/request")
    def edit_winlogon_settings(self, resource_id, request_body, request_type=None, expected_code=200):
        response = self.make_request(
            self.endpoints.resources.winlogon.format(resource_id=resource_id),
            request_type or self.requests_type.PATCH,
            json=request_body,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a PATCH request to /api/request")
    def edit_intelligent_identification(self, resource_id, request_body, request_type=None, expected_code=200):
        response = self.make_request(
            self.endpoints.resources.intel_identif.format(resource_id=resource_id),
            request_type or self.requests_type.PATCH,
            json=request_body,
            expected_code=expected_code,
        )
        return response
