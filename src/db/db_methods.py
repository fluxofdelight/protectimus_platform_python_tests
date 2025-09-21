from src.db.pages.resources.resources_page import ResourcesPageDB
from src.db.pages.tokens.tokens_page import TokensPageDB
from src.db.pages.users.users_page import UsersPageDB


class DatabaseMethods:

    def __init__(self, config=None):
        self.users = UsersPageDB(config)
        self.tokens = TokensPageDB(config)
        self.resources = ResourcesPageDB(config)
