import os
import pytest
from src.connectors import build
from src.connectors.base import BaseConnector
from src.exceptions import SourceUnavailable

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_csv_connector_reads_and_coerces():
    c = build({"type": "csv", "path": "mock_data/core_banking_accounts.csv"}, ROOT)
    rows = c.fetch()
    assert len(rows) == 10
    assert isinstance(rows[0]["balance"], float)
    assert rows[0]["acct_id"] == "A1001"


def test_json_connector():
    c = build({"type": "json", "path": "mock_data/transactions.json"}, ROOT)
    rows = c.fetch()
    assert len(rows) == 8
    assert rows[0]["txn_id"] == "T9001"


def test_sqlite_connector():
    c = build({"type": "sqlite", "path": "mock_data/customers.db", "table": "customers"}, ROOT)
    rows = c.fetch()
    assert len(rows) == 10
    assert {"cust_id", "full_name", "kyc_risk"} <= set(rows[0].keys())


def test_missing_file_raises_source_unavailable():
    c = build({"type": "csv", "path": "mock_data/does_not_exist.csv"}, ROOT)
    with pytest.raises(SourceUnavailable):
        c.fetch()


def test_retry_eventually_gives_up(monkeypatch):
    monkeypatch.setattr(BaseConnector, "FAIL_RATE", 1.0)
    monkeypatch.setattr(BaseConnector, "BACKOFF", 0.0)
    c = build({"type": "csv", "path": "mock_data/core_banking_accounts.csv"}, ROOT)
    with pytest.raises(SourceUnavailable):
        c.fetch()


def test_unknown_source_type_raises():
    with pytest.raises(ValueError):
        build({"type": "ftp", "path": "x"}, ROOT)
