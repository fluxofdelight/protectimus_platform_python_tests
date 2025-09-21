from src.common.db_to_api_format import utils
from src.common.enum_common.winlogon_settings import WinlogonSettings

winlogon_settings = {
    WinlogonSettings.ACCESS_ACCEPT: 1,
    WinlogonSettings.APPLY_MFA: 5,
    WinlogonSettings.SINGLE_FACTOR_BY_IP: 6,
    WinlogonSettings.USER_AUTO_REG: 3,
    WinlogonSettings.SINGLE_FACTOR: 2,
    WinlogonSettings.UNREGISTERED_USER: 0,
    WinlogonSettings.TOKEN_AUTO_REG: 4
}


def get_winlogon_settings_db_string(api_list, _set=False):
    db_string = utils.get_db_string(*api_list, **winlogon_settings)
    return set(db_string.split(",")) if _set else db_string
