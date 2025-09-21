import pytest

from src.models.superuser.client.client_model import ClientModel
from src.models.user.user_model import UserModel


@pytest.fixture(scope="class")
def user(db, api, superuser):
    user = UserModel(db, api, superuser)
    yield user


@pytest.fixture(scope="session")
def client(db, api, superuser):
    client = ClientModel(db, api, superuser)
    yield client
