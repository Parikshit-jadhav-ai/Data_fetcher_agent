from .csv_connector import CSVConnector
from .json_connector import JSONConnector
from .sqlite_connector import SQLiteConnector

# small registry so the agent can pick a connector by config "type"
REGISTRY = {
    "csv": CSVConnector,
    "json": JSONConnector,
    "sqlite": SQLiteConnector,
}


def build(source_cfg, base_dir):
    kind = source_cfg.get("type")
    if kind not in REGISTRY:
        raise ValueError(f"unknown source type: {kind!r}")
    return REGISTRY[kind](source_cfg, base_dir)
