import pytest

from src.models.resource.resource_model import ResourceModel


@pytest.fixture(scope="class")
def resource(db, api, superuser):
    resource = ResourceModel(db, api, superuser)
    yield resource
