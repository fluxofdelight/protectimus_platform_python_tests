import allure
from loguru import logger as log

from src.db.base import BaseDB


class ResourcesPageDB(BaseDB):
    def __init__(self, config=None):
        super().__init__(config)

    @allure.step("Get all resource info by ID from DB")
    def get_all_resource_info_by_id(self, resource_id, json_output=True):
        sql = f"SELECT * FROM resources WHERE id = {resource_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get all resource info by name from DB")
    def get_all_resource_info_by_resource_name(self, resource_name, json_output=True):
        sql = (f"SELECT * FROM resources WHERE name = '{resource_name}' "
               f"AND client_id={self.config.api.client_id};")
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Get number of all resources in DB")
    def get_number_of_resources(self) -> str:
        sql = f"SELECT COUNT(name) FROM resources WHERE client_id={self.config.api.client_id}"
        try:
            number_of_resources = self.read_from_postgres(sql)[0][0]
        except IndexError:
            log.info("No resources created")
            return "0"
        return number_of_resources

    @allure.step("Get random resource from DB")
    def get_random_resource(self, exclude_id=False, client_id=None, json_output=True):
        exclude_id = f" AND id<>{exclude_id}" if exclude_id else ""
        client_data = f"client_id={client_id}" if client_id else f"client_id={self.config.api.client_id}"
        sql = f"""
        SELECT * FROM resources
        WHERE {client_data}{exclude_id} ORDER BY RANDOM() LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get random resource without users and tokens from DB")
    def get_random_resource_without_users_and_tokens(self, json_output=True):
        sql = f"""
            SELECT * FROM resources R
            LEFT JOIN urt URT
            ON R.id=URT.resource_id
            WHERE resource_id IS NULL AND R.client_id={self.config.api.client_id}
            ORDER BY RANDOM()
            LIMIT 1;
        """
        return self.read_from_postgres(sql, True, json_output)

    @allure.step("Get first resource name in the table from DB")
    def get_first_resource_name(self):
        sql = (f"SELECT name FROM resources "
               f"WHERE client_id={self.config.api.client_id} ORDER BY id DESC LIMIT 1;")
        try:
            name = self.read_from_postgres(sql)[0][0]
        except IndexError:
            log.info("No resources created")
            return None
        return name

    @allure.step("Get resource IPs by resource name from DB")
    def get_resource_ips_by_resource_name(self, resource_name):
        sql = f"""
            SELECT ips FROM resources
            WHERE name = '{resource_name}' AND client_id = {self.config.api.client_id};
        """
        return self.read_from_postgres(sql, raise_if_not_found=True)[0][0]

    @allure.step("Verify if IP verification of resource is enabled or not")
    def verify_resource_ip_verification_by_resource_name(self, resource_name):
        sql = f"""
            SELECT ip_verif_enabled FROM resources
            WHERE name = '{resource_name}' AND client_id = {self.config.api.client_id};
        """
        if self.read_from_postgres(sql, raise_if_not_found=True)[0][0] == "true":
            return True
        else:
            return False

    @allure.step("Verify if the resource is enabled or not")
    def verify_resource_enabled_by_resource_name(self, resource_name):
        sql = f"""
            SELECT enabled FROM resources
            WHERE name = '{resource_name}' AND client_id = {self.config.api.client_id};
        """
        if self.read_from_postgres(sql, raise_if_not_found=True)[0][0] == "true":
            return True
        else:
            return False

    @allure.step("Get user resource token info from DB")
    def get_user_resource_token_info_by_id(self, resource_id, json_output=True):
        sql = f"SELECT * FROM urt WHERE resource_id = {resource_id};"
        return self.read_from_postgres(sql, json_output=json_output)

    @allure.step("Verify that an object is assigned to a resource")
    def verify_user_token_assignment(self, db_response: list, user_id=None, token_id=None):
        if not db_response:
            raise Exception("FAILED. Resource doesn't have tokens and users")
        if not token_id and not user_id:
            raise Exception("token_id and user_id are not specified")
        for line in db_response:
            if token_id and user_id:
                if line["token_id"] == token_id and line["user_id"] == user_id:
                    return True
            elif token_id:
                if line["token_id"] == token_id:
                    return True
            elif user_id:
                if line["user_id"] == user_id:
                    return True
        raise Exception("FAILED. Object wasn't assigned to the resource")

    @allure.step("Verify that an object is not assigned to a resource")
    def verify_user_token_not_assigned(self, db_response: list, user_id=None, token_id=None):
        if not db_response:
            log.success("Resource doesn't have tokens and users")
            return True
        if not token_id and not user_id:
            raise Exception("token_id and user_id are not specified")
        for line in db_response:
            if token_id and user_id:
                if line["token_id"] == token_id and line["user_id"] == user_id:
                    raise Exception("FAILED. Object is assigned to the resource")
            elif token_id:
                if line["token_id"] == token_id:
                    raise Exception("FAILED. Object is assigned to the resource")
            elif user_id:
                if line["user_id"] == user_id:
                    raise Exception("FAILED. Object is assigned to the resource")
        log.success("Object is not assigned to the resource")
        return True
