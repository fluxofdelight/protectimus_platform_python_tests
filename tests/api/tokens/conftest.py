import pytest

from src.models.token.token_model import TokenModel
from src.models.token.tokens.mail_model import MailModel
from src.models.token.tokens.smart_model import SmartModel


@pytest.fixture(scope="class")
def token(db, api, superuser):
    token = TokenModel(db, api, superuser)
    yield token


@pytest.fixture(scope="class")
def smart(db, api, token):
    smart = SmartModel(db, api, token)
    yield smart


@pytest.fixture(scope="class")
def mail(db, api, token):
    mail = MailModel(db, api, token)
    yield mail
