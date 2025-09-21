from attr import Factory, attrib, attrs

from src.models.base_model import BaseModel


@attrs
class ClientModel(BaseModel):
    name = attrib(default=Factory(lambda self: f"company_{self.s.random_name()}", takes_self=True))
    balance = attrib(default=25.0)
    custom_tariff_id = attrib(default=None)
    custom_tariff_type = attrib(default="CUSTOM")
    custom_users_tokens = attrib(default=10)
    custom_resources = attrib(default=2)
    custom_admins = attrib(default=1)
    custom_filters = attrib(default=0)
    custom_sms = attrib(default=0)

    @property
    def custom_tariff_body(self):
        return {
            "id": self.custom_tariff_id,
            "type": self.custom_tariff_type,
            "admins": self.custom_admins,
            "filters": self.custom_filters,
            "resources": self.custom_resources,
            "sms": self.custom_sms,
            "usersTokens": self.custom_users_tokens
        }
