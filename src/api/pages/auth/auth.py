from typing import Optional

import allure
from requests import Session

from src.api.pages.base_api import BaseAPI
from src.common.enum_common.email_titles import EmailTitles
from src.configs.config import ConfigWrapper


class Auth(BaseAPI):

    def __init__(self, session: Optional[Session], config):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        super().__init__(self.session, self.config)

    @allure.step("Send a POST request to /api/request")
    def login(self, request_body, expected_code=200, headers=None, set_session=False, request_type=None):
        url_encoded = {"Content-Type": "application/x-www-form-urlencoded"}
        response = self.make_request(
            self.endpoints.auth.login,
            request_type or self.requests_type.POST,
            data=request_body,
            expected_code=expected_code,
            headers={**url_encoded, **headers} if headers else url_encoded,
            set_session=set_session
        )
        return response

    @allure.step("Send a POST request to /api/request")
    def logout(self, expected_code=200, delete_session_header=True, request_type=None):
        response = self.make_request(
            self.endpoints.auth.logout,
            request_type or self.requests_type.POST,
            expected_code=expected_code
        )
        if delete_session_header:
            self.session.headers.pop("Cookie")
        return response

    @allure.step("Send a POST request to /api/request")
    def registration(self, request_body, expected_code=200, set_session=False, request_type=None):
        if set_session and expected_code == 200:
            xsrf_token = self.csrf().json()['token']
            self.session.headers.update({"Cookie": f"XSRF-TOKEN={xsrf_token}"})
        response = self.make_request(
            self.endpoints.auth.register,
            request_type or self.requests_type.POST,
            json=request_body,
            expected_code=expected_code
        )
        return response

    def get_registration_confirm_uuid(self, email):
        confirm_email = self.mailhog.get_last_mail_by_title_kind_and_target(
            self.mailhog.enum.TO, email, EmailTitles.CONFIRM_EMAIL
        )
        return self.mailhog.get_registration_uuid_from_mail(confirm_email)

    @allure.step("Send a POST request to /api/request")
    def registration_confirm(self, request_body, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.auth.confirm_register,
            request_type or self.requests_type.POST,
            json=request_body,
            expected_code=expected_code
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def auth_me(self, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.auth.auth_me,
            request_type or self.requests_type.GET,
            expected_code=expected_code
        )
        return response

    @allure.step("Send an API request to /api/request")
    def assign(self, payload, expected_code=200, request_type=None, _log=True):
        response = self.make_request(
            self.endpoints.auth.assign,
            request_type or self.requests_type.POST,
            json=payload,
            expected_code=expected_code,
            _log=_log
        )
        return response

    @allure.step("Send an API request to /api/request")
    def revoke(self, payload, expected_code=200, request_type=None):
        response = self.make_request(
            self.endpoints.auth.revoke,
            request_type or self.requests_type.POST,
            json=payload,
            expected_code=expected_code
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def csrf(self, expected_code=200, allow_redirects=False, request_type=None):
        response = self.make_request(
            self.endpoints.auth.csrf,
            request_type or self.requests_type.GET,
            expected_code=expected_code,
            allow_redirects=allow_redirects
        )
        return response

    @allure.step("Send a GET request to /api/request")
    def panel(self, expected_code=200, allow_redirects=False, request_type=None):
        response = self.make_request(
            self.endpoints.auth.panel,
            request_type or self.requests_type.GET,
            expected_code=expected_code,
            allow_redirects=allow_redirects
        )
        return response
