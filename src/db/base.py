import threading

import psycopg
from loguru import logger as log
from psycopg.rows import dict_row

from src.configs.config import ConfigWrapper


class BaseDB:
    def __init__(self, config=None):
        self.config = config or ConfigWrapper()

    def read_from_postgres(self, sql, raise_if_not_found=False, json_output=False, _log=True, timeout=20):
        with psycopg.connect(
            host=self.config.postgres.host,
            dbname=self.config.postgres.database,
            user=self.config.postgres.user,
            password=self.config.postgres.password,
            connect_timeout=timeout
        ) as con:
            if not json_output:
                with con.cursor() as cur:
                    self._execute_with_timeout(con, cur, sql, timeout)
                    db_data = cur.fetchall()
            else:
                with con.cursor(row_factory=dict_row) as cur:
                    self._execute_with_timeout(con, cur, sql, timeout)
                    db_data = cur.fetchall()
        if bool(db_data):
            if _log:
                log.success(f"Success DB result. Full query:\n{sql}\nResult:\n{db_data}")
            return db_data
        else:
            if not raise_if_not_found:
                log.info(f"DB has returned empty result. Full query:\n{sql}")
                return None
            else:
                raise Exception(f"Empty result when reading expected data from database\nFull query:\n\n{sql}")

    @staticmethod
    def _execute_with_timeout(conn, cur, sql, timeout=20):
        timeout = 20 if not timeout else timeout
        timer = None
        try:
            timer = threading.Timer(timeout, conn.cancel())
            timer.start()
            cur.execute(sql)
        finally:
            timer.cancel()
