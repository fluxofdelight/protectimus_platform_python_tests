from src.common.db_to_api_format import utils
from src.common.enum_common.algorithms import Algorithms, HmacAlgorithms
from src.common.enum_common.block_type import BlockType
from src.common.enum_common.key_format import KeyFormat
from src.common.enum_common.oath_type import OathType, OtpType
from src.common.enum_common.pin_format import PinFormat
from src.common.enum_common.token_type import TokenType

block_type = {
    BlockType.NONE_BLOCKED: 0,
    BlockType.BLOCKED_BY_ADMIN: 1,
    BlockType.INVALID_OTP: 2,
}

token_type_new = {
    TokenType.software.MAIL: 4,
    TokenType.software.SMART: 6,
}

oath_type = {
    OathType.HOTP: 0,
    OathType.TOTP: 1,
    OathType.OCRA: 2,
    OtpType.HOTP: 0,
    OtpType.TOTP: 1,
    OtpType.OCRA: 2
}

oath_to_otp = {
    OathType.HOTP: OtpType.HOTP,
    OathType.TOTP: OtpType.TOTP,
    OathType.OCRA: OtpType.OCRA
}

algo = {
    Algorithms.SHA1: 0,
    Algorithms.SHA256: 1,
    Algorithms.SHA512: 2,
    HmacAlgorithms.SHA1: 0,
    HmacAlgorithms.SHA256: 1,
    HmacAlgorithms.SHA512: 2
}

algo_to_hmac = {
    Algorithms.SHA1: HmacAlgorithms.SHA1,
    Algorithms.SHA256: HmacAlgorithms.SHA256,
    Algorithms.SHA512: HmacAlgorithms.SHA512
}

hmac_to_algo = {
    HmacAlgorithms.SHA1: Algorithms.SHA1,
    HmacAlgorithms.SHA256: Algorithms.SHA256,
    HmacAlgorithms.SHA512: Algorithms.SHA512
}

key_format = {
    KeyFormat.HEX: 0,
    KeyFormat.BASE32: 1,
    KeyFormat.BASE64: 2
}

pin_format = {
    PinFormat.PIN_BEFORE_OTP: 0,
    PinFormat.PIN_AFTER_OTP: 1
}


def get_api_block_type(db_value):
    return utils.get_api_value(block_type, db_value)


def get_api_token_type(db_value):
    return utils.get_api_value(token_type_new, db_value)


def get_api_oath_type(db_value):
    return utils.get_api_value(oath_type, db_value)


def get_api_algo(db_value):
    return utils.get_api_value(algo, db_value)


def get_api_pin_format(db_value):
    return utils.get_api_value(pin_format, db_value)
