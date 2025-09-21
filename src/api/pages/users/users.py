from typing import Optional

import allure
from requests import Session

from src.api.pages.auth.auth import Auth
from src.api.pages.base_api import BaseAPI
from src.configs.config import ConfigWrapper


class Users(BaseAPI):

    def __init__(self, session: Optional[Session], config):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        self.auth = Auth(self.session, self.config)
        super().__init__(self.session, self.config)

    @allure.step("Send an API request to /api/request")
    def get_users(self, response_size=1000, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.users.default,
            request_type or self.requests_type.GET,
            params=f"size={response_size}",
            expected_code=expected_code
        )
        return response

    @allure.step("Send an API request to /api/request")
    def get_users_quantity(self, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.users.total, request_type or self.requests_type.GET, expected_code=expected_code
        )
        return response

    @allure.step("Send an API request to /api/request")
    def get_user_by_id(self, user_id, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.users.by_id.format(user_id=user_id),
            request_type or self.requests_type.GET,
            expected_code=expected_code
        )
        return response

    @allure.step("Send a POST request to /api/request to create a user")
    def add_user(self, request_body, expected_code=200):
        response = self.make_request(
            self.endpoints.users.default, self.requests_type.POST, json=request_body, expected_code=expected_code
        )
        return response

    @allure.step("Send a PUT request to /api/request to edit the user")
    def edit_user(self, user_id, request_body, expected_code=200, negative=False):
        if negative:
            data = request_body
        else:
            data = self.get_user_by_id(user_id).json()
            data = {**data, **request_body}
        response = self.make_request(
            self.endpoints.users.by_id.format(user_id=user_id),
            self.requests_type.PUT,
            json=data,
            expected_code=expected_code,
        )
        return response

    @allure.step("Send a DELETE request to /api/request")
    def delete_user(self, user_id, expected_code=200):
        response = self.make_request(
            self.endpoints.users.by_id.format(user_id=user_id),
            self.requests_type.DELETE,
            expected_code=expected_code,
        )
        return response
