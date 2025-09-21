def get_db_string(*args, **kwargs):
    db_result = []
    for setting in args:
        db_result.extend([str(kwargs[key]) for key in kwargs.keys() if setting == key])
    return ",".join(db_result)


def get_api_value(_dict, db_value):
    if db_value is None:
        return db_value
    if db_value not in _dict.values():
        return None
    else:
        for api, db in _dict.items():
            if db == db_value:
                return api
