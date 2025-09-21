from attr import attrib, attrs

from src.common.enum_common.block_type import BlockType
from src.common.enum_common.user_type import UserType
from src.configs.config import ConfigWrapper


@attrs
class SuccessUser:
    user_id = attrib(default=None)
    user_type = attrib(default=UserType.DEFAULT_USER)
    login = attrib(default=None)
    alias = attrib(default=None)
    password = attrib(default=None)
    email = attrib(default=None)
    phone = attrib(default=None)
    first_name = attrib(default="John")
    last_name = attrib(default="Doe")
    block = attrib(default=BlockType.NONE_BLOCKED)
    block_time = attrib(default=None)
    client_id = attrib(default=ConfigWrapper().api.client_id)
    creator_name = attrib(default=ConfigWrapper().api.api_login)
    creator_id = attrib(default=ConfigWrapper().api.superuser_id)

    @property
    def body(self):
        return {
            'id': self.user_id,
            'type': self.user_type,
            'login': self.login,
            'alias': self.alias,
            'password': self.password,
            'email': self.email,
            'phoneNumber': self.phone,
            'firstName': self.first_name,
            'secondName': self.last_name,
            'block': self.block,
            'blockTime': self.block_time,
            'clientId': self.client_id,
            'creatorName': self.creator_name,
            'creatorId': self.creator_id
        }
