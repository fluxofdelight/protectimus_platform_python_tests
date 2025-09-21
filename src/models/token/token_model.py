import random
from datetime import datetime

import pyotp
from attr import Factory, attrib, attrs
from loguru import logger

from src.common.db_to_api_format import tokens_db_to_api_format as f
from src.common.enum_common.algorithms import HmacAlgorithms
from src.common.enum_common.oath_type import OathType, OtpType
from src.common.enum_common.pin_format import PinFormat
from src.common.enum_common.token_type import TokenType
from src.common.general_utils import get_token_data_from_json
from src.common.ocra import OCRA
from src.models.base_model import BaseModel


@attrs
class TokenModel(BaseModel):
    name = attrib(default=Factory(lambda self: f"token_{self.s.random_name()}", takes_self=True))
    token_type = attrib(default=random.choice(TokenType.__all__))
    oath_type = attrib(default=OtpType.TOTP)
    algorithm = attrib(default=HmacAlgorithms.SHA1)
    period = attrib(default=30)
    digits = attrib(default=6)
    serial_number = attrib(default=None)
    secret = attrib(default=None)
    secret_encoded = attrib(default=None)
    enabled = attrib(default=True)

    otp = attrib(default=None)
    buffer_otp = attrib(default=None)
    previous_otps = attrib(default=[])
    totp_offset = attrib(default=0)

    pin = attrib(default=None)
    pin_format = attrib(default=PinFormat.PIN_BEFORE_OTP)
    use_pin = attrib(default=False)

    user_id = attrib(default=None)
    admin_id = attrib(default=None)

    timeout_seconds = attrib(default=30)
    max_attempts = attrib(default=1)

    counter = attrib(default=None)
    challenge = attrib(default=None)
    validation_window = attrib(default=1)
    time_drift = attrib(default=0)

    def _user_binding(self, enrollment_data):
        enrollment_data["tokenRegistrationOptions"]["binding"] = {"userId": self.user_id}
        return enrollment_data

    def _pin_setup(self, enrollment_data):
        enrollment_data["tokenRegistrationOptions"]["oathCredentialParams"].update(
            {"pin": self.pin, "pinFormat": self.pin_format}
        )
        return enrollment_data

    @property
    def token_id_body(self):
        return {"tokenId": self.object_id}

    @property
    def otp_body(self):
        return {"otp": self.otp}

    @property
    def otp_challenge_body(self):
        return {"otp": self.otp, "challenge": self.challenge}

    @property
    def sync_body(self):
        return {"challenge": self.challenge, "otp": self.otp}

    @property
    def manage_pin_body(self):
        return {"pin": self.pin, "pinOrder": self.pin_format, "usePin": self.use_pin}

    def parse_db_token_info(self, db_response):
        self.object_id = db_response["id"]
        self.token_type = f.get_api_token_type(db_response["type"])
        self.oath_type = f.get_api_oath_type(db_response["token_type"])
        self.algorithm = f.get_api_algo(db_response["key_algo"])
        self.pin_format = f.get_api_pin_format(db_response["pin_otp_format"])
        self.pin = db_response["pin"]
        self.use_pin = True if db_response["pin"] else False
        self.digits = db_response["digits"]
        self.counter = db_response["counter"]
        self.period = db_response["period"]
        self.name = db_response["name"]
        self.serial_number = db_response["serial_number"]
        self.secret_encoded = db_response["secret"]
        return self

    def generate_otp_with_existing_token(self, counter_offset: int = 0) -> str:
        """
        :param counter_offset: the amount of ticks to add to the time counter
        :returns: OTP value
        """
        if not self.secret:
            raise ValueError(f"Invalid secret key: '{self.secret}'")
        self.algorithm = f.hmac_to_algo.get(self.algorithm) if "Hmac" in self.algorithm else self.algorithm
        if self.oath_type.upper() in OathType.TOTP:
            self.otp = pyotp.TOTP(
                self.secret, digits=self.digits, digest=self.algorithm, interval=self.period
            ).at(datetime.now(), counter_offset)
        elif self.oath_type.upper() in OathType.HOTP:
            counter = self.counter if self.counter is not None else 0
            self.otp = pyotp.HOTP(
                self.secret, digits=self.digits, digest=self.algorithm, initial_count=0
            ).at(int(counter))
        elif self.oath_type.upper() in OathType.OCRA:
            self.otp = OCRA().generate_ocra(self.secret, self.challenge, algorithm=self.algorithm, digits=self.digits)
        else:
            raise ValueError(f"Invalid OATH type provided: {self.oath_type}")
        logger.debug(f"OTP: {self.otp}, offset: {self.totp_offset}, old OTPs: {self.previous_otps}")
        return self.otp

    def get_token_secret(self):
        token_data = get_token_data_from_json(token_id=self.object_id)
        if not token_data:
            raise ValueError("Token wasn't found in a JSON")
        self.secret = token_data["secret"]
        return self.secret
