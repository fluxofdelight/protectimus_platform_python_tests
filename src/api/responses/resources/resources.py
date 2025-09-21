from attr import attrib, attrs

from src.common.enum_common.token_type import TokenType
from src.common.enum_common.winlogon_settings import WinlogonSettings
from src.configs.config import ConfigWrapper


@attrs
class SuccessResource:
    resource_id = attrib(default=None)
    client_id = attrib(default=ConfigWrapper().api.client_id)
    name = attrib(default=None)
    enabled = attrib(default=True)
    failed_attempts_before_lock = attrib(default=3)
    allowed_ips = attrib(default=None)
    ip_check_enabled = attrib(default=False)
    creator_name = attrib(default=ConfigWrapper().api.api_login)
    creator_id = attrib(default=ConfigWrapper().api.superuser_id)
    winlogon_settings = attrib(
        default={
            "winlogonTokenType": TokenType.software.MAIL,
            "local": [WinlogonSettings.APPLY_MFA, WinlogonSettings.ACCESS_ACCEPT],
            "rdp": [WinlogonSettings.APPLY_MFA, WinlogonSettings.ACCESS_ACCEPT],
            "allowedRdpIps": None
        }
    )
    environment = attrib(default=None)

    @property
    def body(self):
        return {
            'id': self.resource_id,
            'clientId': self.client_id,
            'name': self.name,
            'enabled': self.enabled,
            'failedAttemptsBeforeLock': self.failed_attempts_before_lock,
            'allowedIps': self.allowed_ips,
            'ipCheckEnabled': self.ip_check_enabled,
            'creatorName': self.creator_name,
            'creatorId': self.creator_id,
            'winlogonSettings': self.winlogon_settings,
            'environment': self.environment,
        }
