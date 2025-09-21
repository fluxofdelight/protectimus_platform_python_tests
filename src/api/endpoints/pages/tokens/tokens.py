from attr import attrs

from src.api.endpoints.base import BaseEndpoints


@attrs
class TokensEndpoints(BaseEndpoints):

    def __attrs_post_init__(self):
        self.default = self.base_url + "t"
        self.by_id = self.default + "/{token_id}"
        self.token_by_id = self.base_url + "token/{token_id}"
        self.total = self.default + "/total"

        self.enrollment = self.default + "/add"
        self.enrollment_info = self.enrollment + "/{enrollment_id}"
        self.cancel = self.enrollment_info + "/cancel"
        self.finish = self.enrollment_info + "/finish"
        self.status = self.enrollment_info + "/status"

        self.block = self.by_id + "/disable"
        self.unblock = self.by_id + "/enable"
        self.bypass_activate = self.by_id + "/bypass-activate"
        self.bypass_deactivate = self.by_id + "/bypass-deactivate"

        self._oath = self.token_by_id + "/oath"
        self.verification_start = self.default + "/verif/start"
        self.check_otp = self._oath + "/check"
        self.sync = self._oath + "/sync"

        self.auth = self.default + "/auth"
        self.finish_auth = self.auth + "/{auth_id}/finish"
