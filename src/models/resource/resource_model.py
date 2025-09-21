from attr import Factory, attrib, attrs

from src.common.enum_common.intel_identif_type import IntelligentIdentificationType as II
from src.common.enum_common.token_type import TokenType
from src.common.enum_common.winlogon_settings import WinlogonSettings
from src.models.base_model import BaseModel


@attrs
class ResourceModel(BaseModel):
    name = attrib(default=Factory(lambda self: f"res_{self.s.random_name()}", takes_self=True))
    failed_attempts_before_lock = attrib(default=3)
    enabled = attrib(default=True)
    ip_check_enabled = attrib(default=False)
    allowed_ips = attrib(default=Factory(lambda self: self.s.random_ip(5), takes_self=True))
    # Resource objects
    filter_id = attrib(default=None)
    admin_id = attrib(default=None)
    user_id = attrib(default=None)
    token_id = attrib(default=None)
    # Winlogon
    winlogon_token_type = attrib(default=TokenType.software.SMART)
    local_winlogon_settings = attrib(default=[])
    rdp_winlogon_settings = attrib(default=[])
    winlogon_allowed_ips = attrib(default=Factory(lambda self: self.s.random_ip(4), takes_self=True))
    # Intelligent identification
    ii_browser = attrib(default=II.TRUSTED)
    ii_browser_version = attrib(default=II.NORMAL)
    ii_color = attrib(default=II.MINIMAL)
    ii_java = attrib(default=II.TRUSTED)
    ii_language = attrib(default=II.NORMAL)
    ii_os = attrib(default=II.MINIMAL)
    ii_plugins = attrib(default=II.TRUSTED)
    ii_screen_dimension = attrib(default=II.NORMAL)
    ii_window_dimension = attrib(default=II.MINIMAL)

    @property
    def required_api_body(self):
        return {
            "name": self.name,
            "failedAttemptsBeforeLock": self.failed_attempts_before_lock,
            "enabled": self.enabled
        }

    @property
    def ip_req_body(self):
        body = self.required_api_body
        body["ipCheckEnabled"] = self.ip_check_enabled
        body["allowedIps"] = self.allowed_ips
        return body

    @property
    def user_binding_body(self):
        return {
            "resourceId": self.object_id,
            "userId": self.user_id
        }

    @property
    def token_binding_body(self):
        return {
            "resourceId": self.object_id,
            "tokenId": self.token_id
        }

    @property
    def winlogon_body(self):
        return {
            "winlogonTokenType": self.winlogon_token_type,
            "local": self.local_winlogon_settings,
            "rdp": self.rdp_winlogon_settings,
            "allowedRdpIps": self.winlogon_allowed_ips
        }

    @staticmethod
    def get_local_winlogon_settings(
        local_access=True,
        local_2fa=True,
        local_user_auto=False,
        local_single=False,
        local_unreg_user=False,
        local_token_auto=False
    ):
        local = []
        all_local = [
            WinlogonSettings.ACCESS_ACCEPT if local_access else None,
            WinlogonSettings.APPLY_MFA if local_2fa else None,
            WinlogonSettings.USER_AUTO_REG if local_user_auto else None,
            WinlogonSettings.SINGLE_FACTOR if local_single else None,
            WinlogonSettings.UNREGISTERED_USER if local_unreg_user else None,
            WinlogonSettings.TOKEN_AUTO_REG if local_token_auto else None
        ]
        local.extend(value for value in all_local if value is not None)
        return local

    @staticmethod
    def get_rdp_winlogon_settings(
        rdp_access=True,
        rdp_2fa=True,
        rdp_user_auto=False,
        rdp_single=False,
        rdp_unreg_user=False,
        rdp_token_auto=False,
        rdp_ip_access=False
    ):
        rdp = []
        all_rdp = [
            WinlogonSettings.ACCESS_ACCEPT if rdp_access else None,
            WinlogonSettings.APPLY_MFA if rdp_2fa else None,
            WinlogonSettings.USER_AUTO_REG if rdp_user_auto else None,
            WinlogonSettings.SINGLE_FACTOR if rdp_single else None,
            WinlogonSettings.UNREGISTERED_USER if rdp_unreg_user else None,
            WinlogonSettings.TOKEN_AUTO_REG if rdp_token_auto else None,
            WinlogonSettings.SINGLE_FACTOR_BY_IP if rdp_ip_access else None
        ]
        rdp.extend(value for value in all_rdp if value is not None)
        return rdp

    @property
    def intelligent_identification_body(self):
        return {
            "browser": self.ii_browser,
            "browser_ver": self.ii_browser_version,
            "color": self.ii_color,
            "java": self.ii_java,
            "language": self.ii_language,
            "os": self.ii_os,
            "plugins": self.ii_plugins,
            "screen_dimension": self.ii_screen_dimension,
            "window_dimension": self.ii_window_dimension,
        }

    @staticmethod
    def intelligent_identification_invalid_body(key):
        return {
            "browser": key,
            "browser_ver": key,
            "color": key,
            "java": key,
            "language": key,
            "os": key,
            "plugins": key,
            "screen_dimension": key,
            "window_dimension": key,
        }
