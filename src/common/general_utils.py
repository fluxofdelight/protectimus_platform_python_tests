import json
import os
from pathlib import Path

import allure
from loguru import logger as log

from src.common.enum_common.token_enrollment import EnrollmentResult
from src.ui.pages.base_page import BasePage


def validate_actual_and_expected_results(actual, expected, negative=False, _in=False, _log=True):
    if negative:
        condition = actual not in expected if _in else actual != expected
        success_message = "Actual response is not in the expected response" if _in \
            else "Actual response is not equal to expected response (Negative case)"
        failure_message = f"FAILED. Actual:\n{actual}\n is in the expected:\n{expected}" if _in \
            else f"FAILED (Negative case). Actual:\n{actual}\n==\nExpected:\n{expected}"
    else:
        condition = actual in expected if _in else actual == expected
        success_message = "Actual response is in the expected response" if _in \
            else "Actual response is equal to expected response"
        failure_message = f"FAILED. Actual:\n{actual}\n is not in the expected:\n{expected}" if _in \
            else f"FAILED. Actual:\n{actual}\n!=\nExpected:\n{expected}"
    if condition:
        log.success(success_message) if _log else None
        return True
    else:
        raise AssertionError(failure_message)


def insert_token_data_into_json(enrollment_response, finish_response):
    def _insert_data(_file, _f):
        _file.seek(0)
        json.dump(_f, _file)
        _file.truncate()

    def _secret_from_uri(uri):
        _secret = uri[(uri.find("secret=") + 7):(uri.find("&issuer"))] \
            if (None if uri.find("issuer=") == -1 else uri[(uri.find("issuer=") + 7):(uri.find("&algorithm"))]) \
            else uri[(uri.find("secret=") + 7):(uri.find("&algorithm"))]
        return _secret

    if finish_response.get("result") == EnrollmentResult.SUCCEEDED:
        token_id = finish_response["tokenId"]
        token_type = enrollment_response["tokenType"]

        secret = enrollment_response["request"]["secret"]
        if not secret:
            secret = _secret_from_uri(enrollment_response["request"]["qr"])

        fp = os.path.join(Path(__file__).parent.parent, "db", "tokens_secrets.json")

        if not os.path.exists(fp):
            with open(fp, "w") as file:
                json.dump({"tokens": []}, file)

        with open(fp, "r+") as file:
            f = json.load(file)

            if f["tokens"]:
                for token, index in zip(f["tokens"], range(len(f["tokens"]))):
                    if token["token"]["token_id"] == token_id:
                        f["tokens"][index]["token"]["secret"] = secret
                        return _insert_data(file, f)

            f["tokens"].append({
                "token": {
                    "token_id": token_id,
                    "secret": secret,
                    "type": token_type
                }
            })
            return _insert_data(file, f)

    return None


def get_token_data_from_json(token_id=None):
    fp = os.path.join(Path(__file__).parent.parent, "db", "tokens_secrets.json")

    with open(fp) as file:
        f = json.load(file)

        if f["tokens"]:
            for token in f["tokens"]:
                if token["token"]["token_id"] == token_id:
                    return token["token"]

    return None


class UIUtils(BasePage):

    @allure.step("Verify the CSS property of the element")
    def verify_css_property(self, locator, css_value, css_property=None):
        css_property = css_property if css_property else "background-color"
        self.driver.ui_element(locator).with_(timeout=0.5).should(self.have.css_property(css_property, css_value))
        return self
