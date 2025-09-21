from attr import attrs

from src.api.endpoints.base import BaseEndpoints


@attrs
class ResourcesEndpoints(BaseEndpoints):

    def __attrs_post_init__(self):
        self.default = self.base_url + "r"
        self.total = self.default + "/total"
        self.by_id = self.default + "/{resource_id}"
        self.disable = self.by_id + "/disable"
        self.enable = self.by_id + "/enable"

        self.info = self.by_id + "/info"
        self.settings = self.by_id + "/settings"
        self.winlogon = self.settings + "/winlogon"
        self.intel_identif = self.settings + "/env"
