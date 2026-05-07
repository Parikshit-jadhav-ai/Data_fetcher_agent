import csv
from .base import BaseConnector


class CSVConnector(BaseConnector):
    def _read(self):
        with open(self.path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = [self._coerce(r) for r in reader]
        return rows

    @staticmethod
    def _coerce(row):
        # try to make numeric strings actually numeric - keeps mapper simple
        out = {}
        for k, v in row.items():
            if v is None or v == "":
                out[k] = None
                continue
            try:
                if "." in v:
                    out[k] = float(v)
                else:
                    out[k] = int(v)
            except ValueError:
                out[k] = v
        return out
