import sqlite3
from .base import BaseConnector
from ..exceptions import BadConfig


class SQLiteConnector(BaseConnector):
    def _read(self):
        table = self.cfg.get("table")
        if not table:
            raise BadConfig("sqlite source needs a 'table' key")

        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        try:
            cur = con.execute(f"SELECT * FROM {table}")
            return [dict(r) for r in cur.fetchall()]
        finally:
            con.close()
