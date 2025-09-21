from attr import Factory, attrib, attrs

from src.common.enum_common.user_type import UserType
from src.models.base_model import BaseModel


@attrs
class UserModel(BaseModel):
    login = attrib(default=Factory(lambda self: f"user_{self.s.random_name()}", takes_self=True))
    alias = attrib(default=Factory(lambda self: f"alias_{self.login}", takes_self=True))
    email = attrib(default=Factory(lambda self: self.s.random_email(), takes_self=True))
    first_name = attrib(default="John")
    last_name = attrib(default="Doe")
    phone = attrib(default=Factory(lambda self: self.s.random_phone(), takes_self=True))
    user_type = attrib(default=UserType.DEFAULT_USER)
    token_id = attrib(default=None)
    password = attrib(default=Factory(lambda self: self.s.random_password(), takes_self=True))
    new_password = attrib(default=Factory(lambda self: self.s.random_password(), takes_self=True))
    password_exists = attrib(default="************")
    confirm_code = attrib(default=None)

    @property
    def all_api_body(self):
        return {
            'type': self.user_type,
            'login': self.login,
            'alias': self.alias,
            'password': self.password,
            'email': self.email,
            'phoneNumber': self.phone,
            'firstName': self.first_name,
            'secondName': self.last_name,
        }

    @property
    def required_api_body(self):
        return {
            'type': self.user_type,
            'login': self.login
        }

    @property
    def alias_req_body(self):
        body = self.required_api_body
        body["alias"] = self.alias
        return body

    @property
    def email_req_body(self):
        body = self.required_api_body
        body["email"] = self.email
        return body

    @property
    def phone_req_body(self):
        body = self.required_api_body
        body["phoneNumber"] = self.phone
        return body

    @property
    def password_req_body(self):
        body = self.required_api_body
        body["password"] = self.password
        return body

    @property
    def first_name_body(self):
        return {'firstName': self.first_name}

    @property
    def last_name_body(self):
        return {'secondName': self.last_name}
