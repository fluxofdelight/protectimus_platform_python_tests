from attr import Factory, attrib, attrs

from src.common.enum_common.otp_delivery_type import OtpDeliveryType
from src.common.enum_common.token_type import TokenType
from src.models.token.token_model import TokenModel


@attrs
class SmartModel(TokenModel):
    name = attrib(default=Factory(lambda self: f"smart_{self.s.random_name()}", takes_self=True))
    token_type = attrib(default=TokenType.software.SMART)
    serial_number = attrib(default="SMT:")
    issuer = attrib(default="Protectimus")
    with_checksum = attrib(default=True)
    with_secret = attrib(default=False)

    @property
    def enrollment_body(self):
        return {
            "options": {
                "type": self.token_type,
                "info": {"name": self.name},
                "delivery": {
                    "img": None,
                    "method": OtpDeliveryType.QR,
                    "withSecretAndChecksum": self.with_checksum,
                    "withSecret": self.with_secret,
                },
                "creds": {
                    "issuer": self.issuer,
                    "type": self.oath_type.lower() if isinstance(self.oath_type, str) else self.oath_type,
                    "algo": self.algorithm,
                    "period": self.period,
                    "digits": self.digits,
                },
            },
        }

    @property
    def user_body(self):
        return self._user_binding(self.enrollment_body)

    @property
    def pin_body(self):
        return self._pin_setup(self.enrollment_body)
