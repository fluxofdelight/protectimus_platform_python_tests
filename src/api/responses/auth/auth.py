from attr import attrib, attrs

from src.common.enum_common.error_message import ErrorMessage
from src.common.enum_common.token_enrollment import EnrollmentResult, EnrollmentStatus


@attrs
class SuccessCommit:
    result = attrib(default=EnrollmentResult.SUCCEEDED)
    status = attrib(default=EnrollmentStatus.SUCCEEDED)

    @property
    def body(self):
        return {
            'status': self.status,
            'result': self.result
        }


@attrs
class SuccessCommitBypassed:
    result = attrib(default=EnrollmentResult.SUCCEEDED)
    status = attrib(default=EnrollmentStatus.BYPASSED)

    @property
    def body(self):
        return {
            'status': self.status,
            'result': self.result
        }


@attrs
class InvalidOtpFinishAuth:
    succeeded = attrib(default=False)
    result = attrib(default=EnrollmentResult.PENDING)
    status = attrib(default=EnrollmentStatus.STARTED)
    error_message = attrib(default=ErrorMessage.INVALID_OTP)

    @property
    def body(self):
        return {
            'succeeded': self.succeeded,
            'result': self.result,
            'status': self.status,
            'errorMessage': self.error_message
        }
