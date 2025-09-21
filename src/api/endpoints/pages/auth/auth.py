from attr import attrs

from src.api.endpoints.base import BaseEndpoints


@attrs
class AuthEndpoints(BaseEndpoints):

    def __attrs_post_init__(self):
        self.login = self.configs.api_url + "login"
        self.logout = self.configs.api_url + "logout"
        self._mfa = self.configs.api_url + "login/mfa"
        self.mfa_finish = self._mfa + "-finish"
        self.mfa_confirm = self._mfa + "-commit"
        self.register = self.base_url + "register"
        self.confirm_register = self.register + "/confirm"
        self.csrf = self.configs.api_url + "xsrf"
        self.panel = self.configs.api_url + "panel"
        self.default = self.base_url + "a"
        self.auth_me = self.default + "/me"
        self.bind = self.default + "/bind"
        self.assign = self.bind + "/assign"
        self.batch = self.assign + "/batch"
        self.revoke = self.bind + "/revoke"
