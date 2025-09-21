import allure
from attr import Factory, attrib, attrs
from loguru import logger as log

from src.configs.config import ConfigWrapper
from src.models.base_model import BaseModel
from src.models.resource.resource_model import ResourceModel
from src.models.superuser.client.client_model import ClientModel
from src.models.token.token_model import TokenModel
from src.models.user.user_model import UserModel


@attrs
class BaseSuperuser(BaseModel):
    config = attrib(default=Factory(lambda self: ConfigWrapper(), takes_self=True))
    auth_cookies = attrib(default=None)
    xsrf_token = attrib(default=None)
    sessionid = attrib(default=None)
    token_id = attrib(default=None)
    confirm_uuid = attrib(default=None)

    email = attrib(default=Factory(lambda self: self.s.random_email(), takes_self=True))
    first_name = attrib(default=Factory(lambda self: f"F_{self.s.random_name()}", takes_self=True))
    last_name = attrib(default=Factory(lambda self: f"L_{self.s.random_name()}", takes_self=True))
    phone = attrib(default=Factory(lambda self: self.s.random_phone(), takes_self=True))

    password = attrib(default=Factory(lambda self: self.s.random_password(), takes_self=True))
    new_password = attrib(default=Factory(lambda self: self.s.random_password(), takes_self=True))

    client: ClientModel = attrib(default=Factory(lambda self: ClientModel(self.db, self.api, self), takes_self=True))
    user: UserModel = attrib(default=Factory(lambda self: UserModel(self.db, self.api, self), takes_self=True))
    token: TokenModel = attrib(default=Factory(lambda self: TokenModel(self.db, self.api, self), takes_self=True))
    resource: ResourceModel = attrib(default=Factory(
        lambda self: ResourceModel(self.db, self.api, self), takes_self=True)
    )

    @allure.step("Prepare a base superuser")
    def prepare_superuser(self, update_config=True):
        log.info(f"Creating a superuser for the suite: {self.email}")

        register_response = self.api.auth.registration(self.api_reg_body, set_session=True)
        self.api.auth.validate_response_reason(register_response)
        self.confirm_uuid = self.api.auth.get_registration_confirm_uuid(self.email)
        self._validate_unconfirmed_in_db()

        response = self.api.auth.registration_confirm(self.api_reg_confirm_body)
        self.api.auth.validate_response_reason(response)
        self._validate_in_db()

        self._update_config() if update_config else None
        self.get_cookies()
        self._assign_tariff()

        log.info(f"Superuser '{self.email}' was successfully created\n\n\n")
        return self

    def _validate_unconfirmed_in_db(self):
        db_response_admin = self.db.admins.get_all_admin_info_by_email(self.email, json_output=True)[0]
        self.api.auth.validate_response(
            (
                db_response_admin["first_name"],
                db_response_admin["second_name"],
                db_response_admin["phone_number"],
                db_response_admin["confirm_code"],
                db_response_admin["enabled_by_owner"],
                db_response_admin["enabled_by_system_admin"],
            ), (
                self.first_name,
                self.last_name,
                self.phone,
                self.confirm_uuid,
                True,
                True,
            )
        )

        db_response_client = self.db.clients.get_all_client_info_by_id(
            db_response_admin["client_id"], json_output=True
        )[0]
        self.api.auth.validate_response(db_response_client, None, negative=True)
        self.api.auth.validate_response(db_response_client["name"], self.client.name)
        self.api.auth.validate_response(db_response_client["enabled_by_system_admin"], True)

        self.object_id = db_response_admin["id"]
        self.client.object_id = db_response_admin["client_id"]

        return self

    def _validate_in_db(self):
        db_response_admin = self.db.admins.get_all_admin_info_by_id(self.object_id, json_output=True)[0]
        self.api.auth.validate_response(db_response_admin["status"], None)
        self.api.auth.validate_response(db_response_admin["confirm_code"], None)

        return self

    def _update_config(self):
        self.config.api.path.append("client_id")
        self.config.update_config(self.config.api.path, self.client.object_id)
        self.config.api.path.pop()

        self.config.api.path.append("superuser_id")
        self.config.update_config(self.config.api.path, self.object_id)
        self.config.api.path.pop()

        self.config.api.path.append("api_login")
        self.config.update_config(self.config.api.path, self.email)
        self.config.api.path.pop()

        self.config.api.path.append("password")
        self.config.update_config(self.config.api.path, self.password)
        self.config.api.path.pop()

        self.config.reload()

        return self

    def get_cookies(self):
        log.info("Sending login requests to get auth cookies...")

        self.xsrf_token = self.api.auth.csrf().json()['token']
        self.sessionid = self.api.auth.panel(expected_code=302).cookies.get_dict()['SESSIONID']
        pre_cookies = {"Cookie": f"XSRF-TOKEN={self.xsrf_token}; SESSIONID={self.sessionid}"}

        response = self.api.auth.login(
            request_body=self.api_login_body, headers=pre_cookies, set_session=True
        )

        self.xsrf_token = response.cookies['XSRF-TOKEN']
        self.sessionid = response.cookies['SESSIONID']
        self.auth_cookies = {"Cookie": f"XSRF-TOKEN={self.xsrf_token}; SESSIONID={self.sessionid}"}

        log.success("Auth cookies have been retrieved successfully")
        return self

    def _assign_tariff(self):
        self.db.clients.update_balance(self.client.object_id, 1000000)
        self.api.tariffs.configure_custom(self.client.custom_tariff_body)
        self.db.clients.assign_and_activate_tariff(self.client.object_id, 1000)

    @property
    def api_reg_body(self):
        return {
            "email": self.email,
            "firstName": self.first_name,
            "lastName": self.last_name,
            "phoneNumber": self.phone,
            "companyName": self.client.name,
            "employees": self.reg_employees,
            "partner": self.reg_partner,
            "message": self.reg_message
        }

    @property
    def api_reg_confirm_body(self):
        return {"uuid": self.confirm_uuid, "password": self.password}

    @property
    def api_login_body(self):
        return {"username": self.email, "password": self.password}
