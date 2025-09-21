from attr import attrib, attrs

from src.common.enum_common.algorithms import Algorithms
from src.common.enum_common.block_type import BlockType
from src.common.enum_common.error_message import ErrorMessage
from src.common.enum_common.key_format import KeyFormat
from src.common.enum_common.oath_type import OathType
from src.common.enum_common.token_enrollment import EnrollmentResult, EnrollmentStatus
from src.configs.config import ConfigWrapper


@attrs
class SuccessToken:
    token_id = attrib(default=None)
    name = attrib(default=None)
    type = attrib(default=None)
    serial_number = attrib(default=None)
    creation_date = attrib(default=None)
    digits = attrib(default=6)
    enabled = attrib(default=True)
    disabled_until = attrib(default=None)
    block = attrib(default=BlockType.NONE_BLOCKED)
    block_time = attrib(default=None)
    user_id = attrib(default=None)
    creator_name = attrib(default=ConfigWrapper().api.api_login)
    creator_id = attrib(default=ConfigWrapper().api.superuser_id)
    client_id = attrib(default=ConfigWrapper().api.client_id)
    oath = attrib(default=OathType.TOTP)
    algorithm = attrib(default=Algorithms.SHA1)
    key_format = attrib(default=KeyFormat.HEX)
    resource_id = attrib(default=None)

    @property
    def body(self):
        return {
            'id': self.token_id,
            'name': self.name,
            'type': self.type,
            'serialNumber': self.serial_number,
            'creationDate': self.creation_date,
            'digits': self.digits,
            'enabled': self.enabled,
            'disabledUntil': self.disabled_until,
            'block': self.block,
            'blockTime': self.block_time,
            'userId': self.user_id,
            'creatorName': self.creator_name,
            'creatorId': self.creator_id,
            'clientId': self.client_id,
            'oath': self.oath,
            'algorithm': self.algorithm,
            'keyFormat': self.key_format,
            'resourceId': self.resource_id
        }


@attrs
class SuccessEnrollmentFinish:
    error_message = attrib(default=None)
    result = attrib(default=EnrollmentResult.SUCCEEDED)
    status = attrib(default=EnrollmentStatus.SUCCEEDED)
    succeeded = attrib(default=True)
    token_id = attrib(default=None)

    @property
    def body(self):
        return {
            'errorMessage': self.error_message,
            'result': self.result,
            'status': self.status,
            'succeeded': self.succeeded,
            'tokenId': self.token_id
        }


@attrs
class InvalidOtpEnrollmentFinish:
    error_message = attrib(default=ErrorMessage.INVALID_OTP)
    result = attrib(default=EnrollmentResult.FAILED)
    status = attrib(default=EnrollmentStatus.EXHAUSTED)
    succeeded = attrib(default=False)
    token_id = attrib(default=None)

    @property
    def body(self):
        return {
            'errorMessage': self.error_message,
            'result': self.result,
            'status': self.status,
            'succeeded': self.succeeded,
            'tokenId': self.token_id
        }


@attrs
class SuccessFinishAuth:
    succeeded = attrib(default=True)
    result = attrib(default=EnrollmentResult.SUCCEEDED)
    status = attrib(default=EnrollmentStatus.SUCCEEDED)
    error_message = attrib(default=None)

    @property
    def body(self):
        return {
            'succeeded': self.succeeded,
            'result': self.result,
            'status': self.status,
            'errorMessage': self.error_message
        }


@attrs
class BypassedFinishAuth:
    succeeded = attrib(default=True)
    result = attrib(default=EnrollmentResult.SUCCEEDED)
    status = attrib(default=EnrollmentStatus.BYPASSED)
    error_message = attrib(default=None)

    @property
    def body(self):
        return {
            'succeeded': self.succeeded,
            'result': self.result,
            'status': self.status,
            'errorMessage': self.error_message
        }


@attrs
class PrepareCheckOtp:
    serial_number = attrib(default=None)
    name = attrib(default=None)
    token_type = attrib(default=None)

    @property
    def body(self):
        return {
            'serialNumber': self.serial_number,
            'tokenName': self.name,
            'tokenType': self.token_type
        }


@attrs
class PrepareCheckOtpOcra(PrepareCheckOtp):
    challenge = attrib(default=None)

    @property
    def body(self):
        return {
            'serialNumber': self.serial_number,
            'tokenName': self.name,
            'tokenType': self.token_type,
            'challenge': self.challenge
        }


@attrs
class ResultResponse:
    result = attrib(default=True)

    @property
    def body(self):
        return {'result': self.result}
