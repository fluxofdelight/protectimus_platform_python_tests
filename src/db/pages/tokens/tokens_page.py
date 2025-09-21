import allure
from loguru import logger as log

from src.db.base import BaseDB


class TokensPageDB(BaseDB):
    def __init__(self, config=None):
        super().__init__(config)

    @allure.step("Get all token info by ID from DB")
    def get_all_token_info_by_id(self, token_id, json_output=True):
        sql = f"SELECT * FROM tokens WHERE id = {token_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all token info by serial number from DB")
    def get_all_token_info_by_serial(self, serial, client_id=None, json_output=True, raise_if_not_found=False):
        if isinstance(client_id, int):
            client_data = f" AND client_id = {client_id}"
        elif isinstance(client_id, bool):
            client_data = f" AND client_id = {self.config.api.client_id}" if client_id else ""
        else:
            client_data = ""
        sql = f"SELECT * FROM tokens WHERE serial = '{serial}'{client_data};"
        return self.read_from_postgres(sql, json_output=json_output, raise_if_not_found=raise_if_not_found)

    @allure.step("Get all info of the last created token from DB")
    def get_all_info_of_last_created_token(self, json_output=True):
        sql = f"""
            SELECT * FROM tokens
            WHERE client_id = {self.config.api.client_id}
            ORDER BY created DESC LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random token from DB")
    def get_random_token(self, exclude_id=False, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
            SELECT * FROM tokens
            WHERE client_id={self.config.api.client_id}{exclude_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random Smart token with TOTP OATH from DB")
    def get_random_smart_totp(self, exclude_id=False, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
            SELECT * FROM tokens
            WHERE type = 6
            AND token_type = 1
            AND client_id = {self.config.api.client_id}{exclude_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random Smart token with TOTP OATH from DB")
    def get_random_smart_hotp(self, exclude_id=False, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
            SELECT * FROM tokens
            WHERE type = 6
            AND token_type = 0
            AND client_id = {self.config.api.client_id}{exclude_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random Smart token with OCRA OATH from DB")
    def get_random_smart_ocra(self, exclude_id=False, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
            SELECT * FROM tokens
            WHERE type = 6
            AND token_type = 2
            AND client_id = {self.config.api.client_id}{exclude_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random Mail token from DB")
    def get_random_mail(self, exclude_id=False, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
            SELECT * FROM tokens
            WHERE type = 4 AND client_id = {self.config.api.client_id}{exclude_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random token not assigned to any resource from DB")
    def get_random_token_not_assigned_to_resource(self, client_id=None, json_output=True):
        client_data = f"client_id={client_id}" if client_id else f"client_id={self.config.api.client_id}"
        sql = f"""
            SELECT * FROM tokens T
            LEFT JOIN urt URT
            ON T.id=URT.token_id
            WHERE token_id IS NULL
            AND T.user_id IS NULL
            AND T.{client_data}
            ORDER BY RANDOM()
            LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random token assigned to a resource from DB")
    def get_random_token_assigned_to_resource(self, json_output=True):
        sql = f"""
            SELECT * FROM tokens T
            LEFT JOIN urt URT
            ON T.id=URT.token_id
            WHERE token_id=id
            AND T.user_id IS NULL
            AND T.client_id={self.config.api.client_id}
            ORDER BY RANDOM()
            LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get number of all tokens in DB")
    def get_number_of_tokens(self) -> str:
        sql = f"SELECT COUNT(id) FROM tokens WHERE client_id={self.config.api.client_id}"
        try:
            number_of_tokens = self.read_from_postgres(sql)[0][0]
        except IndexError:
            log.info("No tokens created")
            return "0"
        return number_of_tokens
