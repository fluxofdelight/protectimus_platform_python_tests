from requests import Session

from src.api.pages.auth.auth import Auth
from src.api.pages.resources.resources import Resources
from src.api.pages.tokens.tokens import Tokens
from src.api.pages.users.users import Users
from src.configs.config import ConfigWrapper


class ApiMethods:

    def __init__(self, config, session):
        self.session = session or Session()
        self.config = config or ConfigWrapper()
        self.auth = Auth(self.session, config)
        self.users = Users(self.session, config)
        self.resources = Resources(self.session, config)
        self.tokens = Tokens(self.session, config)
