from datetime import datetime, timezone

from attr import Factory, attrib, attrs

from src.common.enum_common.error_message import ErrorMessage
from src.common.enum_common.failure_reasons import FailureReasons
from src.common.enum_common.http_errors import HttpErrors


# noqa
def contains_in_http_errors_enum_validator(instance, attribute, value: str):
    assert value in HttpErrors


def format_expected_response(expected_response: dict, keys: list[str] | dict, values: list):
    """
    Formats the values in the expected_response dictionary based on the provided keys and values.

    :param expected_response: Dictionary with expected response
    :param keys: Keys whose values have to be formatted. List of keys can contain 1 key, if it is dict whose keys are
                 need to be formatted and their number equals len(values)
    :param values: Values to be formatted. List of values can contain 1 value, if it is the same for all keys
    :return: Updated expected_response dictionary with formatted values
    """
    def format_single_key_value_pairs(_key, _value):
        if isinstance(expected_response[_key], dict):
            for k in expected_response[_key]:
                expected_response[_key][k] = type(_value)(expected_response[_key][k].format(_value))
        else:
            expected_response[_key] = type(_value)(expected_response[_key].format(_value))

    if len(keys) > 1 and len(values) == 1:
        for key in keys:
            format_single_key_value_pairs(key, values[0])
    elif len(keys) == len(values):
        for key, value in zip(keys, values):
            format_single_key_value_pairs(key, value)
    elif len(keys) == 1 and len(values) > 1:
        key = keys[0]
        assert isinstance(expected_response[key], dict), "If only one key is specified, it must be a dict"
        assert len(expected_response[key]) == len(values), "Mismatch between dict keys and values length"
        for sub_key, value in zip(expected_response[key], values):
            expected_response[key][sub_key] = type(value)(expected_response[key][sub_key].format(value)) \
                if value is not None else value
    else:
        raise ValueError("Invalid input data. Expected one of the following conditions:\n"
                         "1. len(keys) == len(values)\n"
                         "2. len(values) == 1 and len(keys) > 1\n"
                         f"Current: len(keys) = {len(keys)}, len(values) = {len(values)}")
    return expected_response


@attrs
class ErrorResponse:
    error = attrib(validator=contains_in_http_errors_enum_validator,
                   on_setattr=contains_in_http_errors_enum_validator)
    # Shortened timestamp because of the difference in seconds
    timestamp = attrib(default=Factory(
        lambda self: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M"), takes_self=True)
    )
    status: int = attrib(default=None)
    message = attrib(default="")
    path = attrib(default=None)

    @property
    def body(self):
        return {
            'timestamp': self.timestamp,
            'status': self.status,
            'error': self.error,
            'message': self.message,
            'path': self.path
        }


@attrs
class InvalidCredentialsResponse:
    error = attrib(default=FailureReasons.INVALID_CREDENTIALS)
    message = attrib(default=ErrorMessage.BAD_CREDENTIALS)

    @property
    def body(self):
        return {'error': self.error, 'message': self.message}
