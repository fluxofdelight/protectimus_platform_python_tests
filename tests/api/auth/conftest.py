import pytest

from src.models.superuser.base_superuser import BaseSuperuser


@pytest.fixture(scope="class")
def random_superuser(db, api, project_config):
    superuser = BaseSuperuser(db, api, None, config=project_config)
    yield superuser
