import socket
import urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo

from requests import Session

from src.common.db_to_api_format import tokens_db_to_api_format as f
from src.common.enum_common.oath_type import OtpType
from src.configs.config import ConfigWrapper


class APIUtils:
    def __init__(self, session: Session, config):
        self.session = session or Session()
        self.sms_env = ConfigWrapper().configuration.sms.upper()
        if self.sms_env == "SMSC":
            self.config = config or ConfigWrapper().smsc
        elif self.sms_env == "SMPP":
            self.config = config or ConfigWrapper().smpp
        else:
            self.config = config

    @staticmethod
    def path_cutter(url):
        return url.removeprefix(ConfigWrapper().api.api_url[:-1])

    @staticmethod
    def uri_parser(uri):
        oath_type = uri[(uri.find("//") + 2):(uri.find("/", (uri.find("//")) + 2))]
        name = uri[(uri.find("//") + 7):(uri.find("?"))]
        issuer = None if uri.find("issuer=") == -1 else uri[(uri.find("issuer=") + 7):(uri.find("&algorithm"))]
        secret = uri[(uri.find("secret=") + 7):(uri.find("&issuer"))] if issuer \
            else uri[(uri.find("secret=") + 7):(uri.find("&algorithm"))]
        algorithm = uri[(uri.find("algorithm=") + 10):(uri.find("&digits"))]
        digits = uri[(uri.find("digits=") + 7):(uri.find("&period"))]
        if uri.find("counter=") == -1:
            counter = None
            period = uri[(uri.find("period=") + 7):]
        else:
            counter = uri[(uri.find("counter=") + 8):]
            period = uri[(uri.find("period=") + 7):(uri.find("&counter"))]
        return {
            "type": oath_type,
            "name": name,
            "secret": secret,
            "issuer": issuer,
            "algorithm": algorithm,
            "digits": digits,
            "period": period,
            "counter": counter
        }

    @staticmethod
    def get_db_string_from_intelligent_identification_body(response):
        return response.request.body.decode("utf-8").strip('{').strip('}').replace('"', '').replace(' ', '')

    def get_otp_smsc(self, phone):
        url = "https://sms.com/api/get_messages=1"
        date = datetime.now(ZoneInfo("EET")).strftime("%d.%m.%Y")
        response = self.session.post(
            url,
            params=f"&login={self.config.smsc_login}&pass={self.config.smsc_password}&phone={phone}&start={date}",
        ).text
        if response == "ERROR = 3 (message not found)":
            raise Exception(f"Cannot get OTP from SMS. Phone number: {phone}")
        otp = "".join(response.split(",")).split()["".join(response.split(",")).split().index("type") - 1]
        return otp

    def get_otp_smpp(self, phone):
        raise NotImplementedError

    def get_otp_from_sms(self, phone):
        if self.sms_env == "SMSC":
            return self.get_otp_smsc(phone)
        elif self.sms_env == "SMPP":
            return self.get_otp_smpp(phone)
        else:
            raise Exception(f"Invalid SMS provider type. Config value: {self.sms_env}. Can be SMSC, SMPP")

    @staticmethod
    def date_convert(d, z="UTC", add_z=True):
        result = d.astimezone(ZoneInfo(key=z)).strftime('%Y-%m-%dT%H:%M:%S.%f').rstrip('0').rstrip('.')
        if str(d.microsecond).endswith("0000"):
            result += "0"
        return result + "Z" if add_z else result

    @staticmethod
    def get_uri(_type, name, secret, issuer, algo, digits, period, counter=None):
        def uri_encode(text):
            return urllib.parse.quote(text, encoding="utf-8").replace("=", "%20")

        _type = f.oath_to_otp[_type].lower() if "OATH" in _type else _type.lower()
        algo = f.hmac_to_algo[algo].upper() if "Hmac" in algo else algo.upper()
        uri = (
            f"otpauth://{_type}/{uri_encode(name)}?secret={secret}"
            + (f"&issuer={uri_encode(issuer)}" if issuer else "")
            + (f"&algorithm={algo}" if algo else "")
            + (f"&digits={digits}" if digits else "")
            + (f"&period={period}" if period else "")
            + (f"&counter={counter}" if _type == OtpType.HOTP.lower() else "")
        )
        return uri

    @staticmethod
    def get_local_ip():
        hostname = socket.gethostname()
        return socket.gethostbyname(hostname)
