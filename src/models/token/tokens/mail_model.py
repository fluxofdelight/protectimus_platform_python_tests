from attr import Factory, attrib, attrs

from src.common.enum_common.otp_delivery_type import OtpDeliveryType
from src.common.enum_common.token_type import TokenType
from src.models.token.token_model import TokenModel


@attrs
class MailModel(TokenModel):
    name = attrib(default=Factory(lambda self: f"mail_{self.s.random_name()}", takes_self=True))
    token_type = attrib(default=TokenType.software.MAIL)
    serial_number = attrib(default=Factory(lambda self: self.s.random_email(), takes_self=True))

    @property
    def enrollment_body(self):
        return {
            "options": {
                "type": self.token_type,
                "info": {"name": self.name, "serialNumber": self.serial_number},
                "creds": {"digits": self.digits},
                "delivery": {"method": OtpDeliveryType.MAIL}
            }
        }

    @property
    def user_body(self):
        return self._user_binding(self.enrollment_body)

    @property
    def pin_body(self):
        return self._pin_setup(self.enrollment_body)
