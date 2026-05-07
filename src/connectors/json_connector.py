import json
from .base import BaseConnector


class JSONConnector(BaseConnector):
    def _read(self):
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            # tolerate either a list or a dict with a "records" key
            data = data.get("records") or data.get("data") or [data]
        return list(data)
