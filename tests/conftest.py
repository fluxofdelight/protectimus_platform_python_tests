import allure
import pytest
from loguru import logger
from requests import Session

from src.api.api_methods import ApiMethods
from src.common.logger import ConfigurateLogger
from src.configs.config import ConfigWrapper
from src.db.db_methods import DatabaseMethods
from src.models.superuser.base_superuser import BaseSuperuser


@pytest.fixture(autouse=True, scope="session")
def superuser(api: ApiMethods, db, project_config):
    superuser = BaseSuperuser(db, api, None, config=project_config)

    superuser.prepare_superuser()
    yield superuser

    logger.info("Teardown\n\n")
    api.auth.logout()


@pytest.fixture(scope="session", autouse=True)
def session():
    yield Session()


@pytest.fixture(scope="session")
def project_config():
    return ConfigWrapper()


@pytest.fixture(scope="session")
def api(project_config, session):
    return ApiMethods(project_config, session)


@pytest.fixture(scope="session")
def db(project_config):
    return DatabaseMethods(project_config)


@pytest.fixture(autouse=True, scope="session")
def log(project_config):
    ConfigurateLogger(project_config)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    """
    Allure report with a screenshot
    """
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        xfail = hasattr(report, "wasxfail")
        # check if test failed
        if (report.skipped and xfail) or (report.failed and not xfail):
            is_frontend_test = True if "init_driver" in item.fixturenames else False
            if is_frontend_test:
                driver_fixture = item.funcargs["request"]
                allure.attach(
                    driver_fixture.cls.driver.get_screenshot_as_png(),
                    name=item.name,
                    attachment_type=allure.attachment_type.PNG,
                )
