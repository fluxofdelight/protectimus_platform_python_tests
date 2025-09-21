import random

import allure
import pytest

from src.api.responses.base import ErrorResponse
from src.api.responses.users.users import SuccessUser
from src.common import string_utils as s
from src.models.user.user_model import UserModel


@allure.suite("User creating tests")
class TestCreateUser:

    @pytest.mark.smoke
    @pytest.mark.regress
    def test_create_user_with_all_settings(self, api, db, user):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with all available settings
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the DB response with the API response

        Expected result:
            1. User was successfully created with all settings
        """
        response = api.users.add_user(user.all_api_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        user.object_id = db_response["id"]
        expected_response = SuccessUser(
            user_id=user.object_id,
            login=user.login,
            password=user.password_exists,
            alias=user.alias,
            email=user.email,
            phone=user.phone,
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(
            (
                db_response["alias"],
                db_response["email"],
                db_response["phone_number"],
                db_response["first_name"],
                db_response["second_name"],
                db_response["creator_name"],
                db_response["creator_id"]
            ), (
                user.alias,
                user.email,
                user.phone,
                user.first_name,
                user.last_name,
                user.parent.email,
                user.parent.object_id
            )
        )
        api.users.validate_response(db_response["password"], None, negative=True)

    @pytest.mark.negative
    def test_create_user_with_empty_payload(self, api, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with an empty payload
            2. Validate error response

        Expected result:
            1. User cannot be created with an empty payload
        """
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(None, expected_code).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_user_with_same_login_and_alias(self, api, db, user, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with the same login and alias
            2. Validate error response
            3. Verify that a user wasn't created in the DB

        Expected result:
            1. User cannot be created with the same login and alias
        """
        user.alias = user.login
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.all_api_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_login(user.login)
        api.users.validate_response(db_response, None)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_user_with_existing_login(self, api, db, user, expected_code=400):
        """
        Steps:
            1. Get random user from the DB and retrieve its login
            2. Send a POST request to /api/request/ to create a user with an existing login "{login}"
            3. Validate error response
            4. Verify there is only one user with login "{login}" in DB

        Expected result:
            1. User cannot be created with an existing login
        """
        user.login = db.users.get_random_user(json_output=True)[0]["login"]
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.required_api_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_login(user.login)
        api.users.validate_response(len(db_response), 1)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_user_with_existing_alias(self, api, db, user, expected_code=400):
        """
        Steps:
            1. Get random user from the DB and retrieve its alias
            2. Send a POST request to /api/request/ to create a user with an existing alias "{alias}"
            3. Validate error response
            4. Verify there is only one user with alias "{alias}" in DB

        Expected result:
            1. User cannot be created with an existing alias
        """
        existing_alias = db.users.get_random_user_with_alias(json_output=True)[0]["alias"]
        user.alias = existing_alias
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.alias_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_alias(existing_alias)
        api.users.validate_response(len(db_response), 1)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_user_with_existing_email(self, api, db, user, expected_code=400):
        """
        Steps:
            1. Get random user from the DB and retrieve its email
            2. Send a POST request to /api/request/ to create a user with an existing email "{email}"
            3. Validate error response
            4. Verify there is only one user with email "{email}" in DB

        Expected result:
            1. User cannot be created with an existing email
        """
        existing_email = db.users.get_random_user_with_email(json_output=True)[0]["email"]
        user.email = existing_email
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.email_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_email(existing_email)
        api.users.validate_response(len(db_response), 1)

    @pytest.mark.negative
    @pytest.mark.regress
    def test_create_user_with_existing_phone(self, api, db, user, expected_code=400):
        """
        Steps:
            1. Get random user from the DB and retrieve it's phone
            2. Send a POST request to /api/request/ to create a user with an existing phone "{phone}"
            3. Validate error response (mb 400 status code)
            4. Verify there is only one user with phone "{phone}" in DB

        Expected result:
            1. User cannot be created with an existing phone
        """
        existing_phone = db.users.get_random_user_with_phone(json_output=True)[0]["phone_number"]
        user.phone = existing_phone
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.phone_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_phone(existing_phone)
        api.users.validate_response(len(db_response), 1)

    @pytest.mark.parametrize(
        "login",
        [
            f"{s.random_name(4)}_!@#$%^&*()+<>?.,/|`~=",
            f"{s.random_name(1)}",
            f"{s.random_name(50)}",
            f"{s.random_name(4)}_логин",
            f"  {s.random_name()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_login(self, login, api, db, user):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid login
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the login of user in DB

        Expected result:
            1. User was successfully created with valid login
        """
        user.login = login
        response = api.users.add_user(user.required_api_body).json()
        db_response = db.users.get_all_user_info_by_login(login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"], login=login, creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "login",
        [
            None,
            "",
            "   ",
            f"{s.random_name(51)}",
        ]
    )
    def test_create_user_with_invalid_login(self, login, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid login
            2. Validate response
            3. Verify a user hasn't been created in DB
            4. Verify the login of user in DB

        Expected result:
            1. User wasn't created with invalid login
        """
        user = UserModel(db, api, superuser)
        user.login = login
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.required_api_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_login(login)
        api.users.validate_response(db_response, None)

    @pytest.mark.parametrize(
        "alias",
        [
            f"{s.random_name(4)}_-@~!#%+.$",
            f"{s.random_name(1)}",
            f"{s.random_name(50)}",
            f"{s.random_name(4)}_алиас",
            f"  {s.random_name()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_alias(self, alias, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid alias
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the alias of user in DB

        Expected result:
            1. User was successfully created with valid alias
        """
        user = UserModel(db, api, superuser)
        user.alias = alias
        response = api.users.add_user(user.alias_req_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"], login=user.login, alias=alias, creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["alias"], alias)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "alias",
        [
            "   ",
            f"{s.random_name(51)}",
        ]
    )
    def test_create_user_with_invalid_alias(self, alias, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid alias
            2. Validate response
            3. Verify a user hasn't been created in DB
            4. Verify the alias of user in DB

        Expected result:
            1. User wasn't created with invalid alias
        """
        user = UserModel(db, api, superuser)
        user.alias = alias
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.alias_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_alias(alias)
        api.users.validate_response(db_response, None)

    @pytest.mark.parametrize(
        "email",
        [
            s.random_email('max'),
            f"{s.random_name().upper()}@protectimus.com",
            s.random_email(1, "p.co"),
            f"test-1_email.lo+{s.random_name(4)}@protectimus.com",
            f"  {s.random_email()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_email(self, email, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid email
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the email of user in DB

        Expected result:
            1. User was successfully created with valid email
        """
        user = UserModel(db, api, superuser)
        user.email = email
        response = api.users.add_user(user.email_req_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"], login=user.login, email=email, creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["email"], email)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "email",
        [
            "   ",
            "a@b.c",
            f"{s.random_email(85, negative=True)}",
            "name@domain.",
            "name@domain",
            "name@",
            "name@@domain.com",
            "почта@domain.com",
            "!na%m*e@dom&ain.co",
            "name@domain,com",
            f"{s.random_email(domain='-domain.co')}",
            ".name@domain.com",
            "name.@domain.com",
            "-name@domain.com",
            "name-@domain.com",
            "na me@domain.com",
        ]
    )
    def test_create_user_with_invalid_email(self, email, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid email
            2. Validate response
            3. Verify a user hasn't been created in DB
            4. Verify the email of user in DB

        Expected result:
            1. User wasn't created with invalid email
        """
        user = UserModel(db, api, superuser)
        user.email = email
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.email_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_email(email)
        api.users.validate_response(db_response, None)

    @pytest.mark.parametrize(
        "phone",
        [
            f"{s.random_phone(with_plus=True)}",
            f"{s.random_phone(10)}",
            f"{s.random_phone(15)}",
            f"+38 (095) 123-45-{random.randint(100, 999)}",
            f"  {s.random_phone()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_phone(self, phone, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid phone
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the phone of user in DB

        Expected result:
            1. User was successfully created with valid phone
        """
        user = UserModel(db, api, superuser)
        user.phone = phone
        response = api.users.add_user(user.phone_req_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"],
            login=user.login,
            phone=s.parse_phone(phone),
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["phone_number"], s.parse_phone(phone))

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "phone",
        [
            "   ",
            f"{s.random_phone(9)}",
            f"{s.random_phone(16)}",
            f"{s.random_phone()}abc",
            f"#{s.random_phone()}*"
        ]
    )
    def test_create_user_with_invalid_phone(self, phone, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid phone
            2. Validate response
            3. Verify a user hasn't been created in DB
            4. Verify the phone of user in DB

        Expected result:
            1. User wasn't created with invalid phone
        """
        user = UserModel(db, api, superuser)
        user.phone = phone
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.phone_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
        db_response = db.users.get_all_user_info_by_phone(phone)
        api.users.validate_response(db_response, None)

    @pytest.mark.parametrize(
        "first_name",
        [
            None,
            "",
            f"{s.random_name(50)}",
            f"{s.random_name()}".upper(),
            f"{s.random_name(1)}",
            "*$(#&@%)(+?!/",
            f"{s.random_name()} {s.random_name(3)} {s.random_name(5)}",
            f"  {s.random_name()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_first_name(self, first_name, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid first name
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the first name of user in DB

        Expected result:
            1. User was successfully created with valid first name
        """
        user = UserModel(db, api, superuser)
        user.first_name = first_name
        response = api.users.add_user(user.first_name_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"],
            login=user.login,
            first_name=first_name,
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["first_name"], first_name)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "first_name",
        [
            "   ",
            f"{s.random_name(51)}",
        ]
    )
    def test_create_user_with_invalid_first_name(self, first_name, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid first name
            2. Validate response

        Expected result:
            1. User wasn't created with invalid first name
        """
        user = UserModel(db, api, superuser)
        user.first_name = first_name
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.first_name_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "last_name",
        [
            None,
            "",
            f"{s.random_name(50)}",
            f"{s.random_name()}".upper(),
            f"{s.random_name(1)}",
            "*$(#&@%)(+?!/",
            f"{s.random_name()} {s.random_name(3)} {s.random_name(5)}",
            f"  {s.random_name()}  ",  # strips in UI
        ]
    )
    def test_create_user_with_valid_last_name(self, last_name, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid last name
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify the last name of user in DB

        Expected result:
            1. User was successfully created with valid last name
        """
        user = UserModel(db, api, superuser)
        user.last_name = last_name
        response = api.users.add_user(user.last_name_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"],
            login=user.login,
            last_name=last_name,
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["second_name"], last_name)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "last_name",
        [
            "   ",
            f"{s.random_name(51)}",
        ]
    )
    def test_create_user_with_invalid_last_name(self, last_name, api, db, superuser, expected_code=400):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid last name
            2. Validate response

        Expected result:
            1. User wasn't created with invalid last name
        """
        user = UserModel(db, api, superuser)
        user.last_name = last_name
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.last_name_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)

    @pytest.mark.parametrize(
        "password",
        [
            f"{s.random_password(100)}",
            f"{s.random_password(8)}",
            f"{s.random_password()}_пароль",
        ]
    )
    def test_create_user_with_valid_password(self, password, api, db, superuser):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with valid password
            2. Validate response
            3. Verify a user has been created in DB
            4. Verify that user has a password

        Expected result:
            1. User was successfully created with valid password
        """
        user = UserModel(db, api, superuser)
        user.password = password
        response = api.users.add_user(user.password_req_body).json()
        db_response = db.users.get_all_user_info_by_login(user.login, json_output=True)[0]
        api.users.validate_response(db_response, None, negative=True)
        expected_response = SuccessUser(
            user_id=db_response["id"],
            login=user.login,
            password=user.password_exists,
            creator_name=db_response["creator_name"]
        ).body
        api.users.validate_response(response, expected_response)
        api.users.validate_response(db_response["password"], None, negative=True)

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "password",
        [
            "   ",
            f"{s.random_password(101, negative=True)}",
            f"{s.random_password(7, negative=True)}",
            f"{s.random_password(1, negative=True)}",
            "  S e c u r e  p a s s w o r D  "
        ]
    )
    def test_create_user_with_invalid_password(
        self,
        password,
        api,
        db,
        superuser,
        expected_code=400
    ):
        """
        Steps:
            1. Send a POST request to /api/request/ to create a user with invalid password
            2. Validate response

        Expected result:
            1. User wasn't created with invalid last name
        """
        user = UserModel(db, api, superuser)
        user.password = password
        endpoint = api.users.endpoints.users.default
        expected_response = ErrorResponse(
            error=api.users.http_errors.get_error_from_code(expected_code),
            status=expected_code,
            path=api.users.api_utils.path_cutter(endpoint)
        ).body
        response = api.users.add_user(user.password_req_body, expected_code=expected_code).json()
        api.users.validate_error_response(response, expected_response)
