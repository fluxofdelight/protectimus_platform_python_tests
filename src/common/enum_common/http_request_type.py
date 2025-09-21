from common.enum_common.base_enum import EnumMetaclass


class HttpRequestType(metaclass=EnumMetaclass):
    GET = "get"
    POST = "post"
    PATCH = "patch"
    PUT = "put"
    DELETE = "delete"

    __all__ = [GET, POST, PATCH, PUT, DELETE]
