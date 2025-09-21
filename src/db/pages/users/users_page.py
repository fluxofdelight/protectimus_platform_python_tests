import allure
from loguru import logger as log

from src.db.base import BaseDB


class UsersPageDB(BaseDB):
    def __init__(self, config=None):
        super().__init__(config)

    @allure.step("Get all user info by ID from DB")
    def get_all_user_info_by_id(self, user_id, json_output=False):
        sql = f"SELECT * FROM users WHERE id = {user_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all user info by login from DB")
    def get_all_user_info_by_login(self, login, json_output=False):
        sql = f"SELECT * FROM users WHERE login = '{login}' AND client_id = {self.config.api.client_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all user info by alias from DB")
    def get_all_user_info_by_alias(self, alias, json_output=False):
        sql = f"SELECT * FROM users WHERE alias = '{alias}' AND client_id = {self.config.api.client_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all user info by email from DB")
    def get_all_user_info_by_email(self, email, json_output=False):
        sql = f"SELECT * FROM users WHERE email = '{email}' AND client_id = {self.config.api.client_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all user info by phone from DB")
    def get_all_user_info_by_phone(self, phone, json_output=False):
        sql = f"SELECT * FROM users WHERE phone='{phone}' AND client_id={self.config.api.client_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get first user login in the table from DB")
    def get_first_user_login(self, json_output=False):
        sql = f"SELECT login FROM users WHERE client_id={self.config.api.client_id} ORDER BY id DESC LIMIT 1;"
        try:
            login = self.read_from_postgres(sql, json_output=json_output)[0][0]
        except IndexError:
            log.info("No users created")
            return None
        return login

    @allure.step("Get first user info in the table from DB")
    def get_first_user_id(self, json_output=False):
        sql = f"SELECT id FROM users WHERE client_id={self.config.api.client_id} ORDER BY id DESC LIMIT 1;"
        try:
            user_id = self.read_from_postgres(sql, json_output=json_output)[0][0]
        except IndexError:
            log.info("No users created")
            return None
        return user_id

    @allure.step("Get number of all users in DB")
    def get_number_of_users(self) -> str:
        sql = f"SELECT COUNT(login) FROM users WHERE client_id={self.config.api.client_id}"
        try:
            number_of_users = self.read_from_postgres(sql)[0][0]
        except IndexError:
            log.info("No users created")
            return "0"
        return number_of_users

    @allure.step("Get random user from DB")
    def get_random_user(self, exclude_id=False, json_output=False):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        sql = f"""
        SELECT * FROM users
        WHERE client_id={self.config.api.client_id}{exclude_id}
        ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random user with alias from DB")
    def get_random_user_with_alias(self, json_output=False):
        sql = f"""
            SELECT * FROM users
            WHERE alias IS NOT NULL AND client_id={self.config.api.client_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random user with email from DB")
    def get_random_user_with_email(self, json_output=False):
        sql = f"""
            SELECT * FROM users
            WHERE email IS NOT NULL AND client_id={self.config.api.client_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random user with phone from DB")
    def get_random_user_with_phone(self, json_output=False):
        sql = f"""
            SELECT * FROM users
            WHERE phone IS NOT NULL AND client_id={self.config.api.client_id}
            ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random user not assigned to any resource from DB")
    def get_random_user_not_assigned_to_resource(self, client_id=None, json_output=True):
        client_data = f"client_id={client_id}" if client_id else f"client_id={self.config.api.client_id}"
        sql = f"""
            SELECT * FROM users U
            LEFT JOIN urt URT
            ON U.id=URT.user_id
            WHERE user_id IS NULL AND U.{client_data}
            ORDER BY RANDOM()
            LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get random user assigned to a resource from DB")
    def get_random_user_assigned_to_resource(self, json_output=False):
        sql = f"""
            SELECT * FROM users U
            LEFT JOIN urt URT
            ON U.id=URT.user_id
            WHERE user_id=id
            AND U.client_id={self.config.api.client_id}
            ORDER BY RANDOM()
            LIMIT 1;
        """
        return self.read_from_postgres(sql, json_output=json_output)
