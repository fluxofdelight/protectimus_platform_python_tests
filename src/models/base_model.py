from attr import attrib, attrs
from attr.validators import instance_of

from src.common import string_utils
from src.db.db_methods import DatabaseMethods


@attrs
class BaseModel:
    db: DatabaseMethods = attrib(validator=instance_of(DatabaseMethods))
    api = attrib()
    parent = attrib()
    object_id = attrib(default=None)
    s = string_utils
