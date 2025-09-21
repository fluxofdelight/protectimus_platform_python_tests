from src.common.db_to_api_format import utils
from src.common.enum_common.block_type import BlockType

block_type = {
    BlockType.NONE_BLOCKED: 0,
    BlockType.BLOCKED_BY_ADMIN: 1,
    BlockType.INVALID_LOGIN: 2,
    BlockType.INVALID_OTP: 3,
}


def get_api_block_type(db_value):
    return utils.get_api_value(block_type, db_value)
