import os
import json
import pytest
from src.agent import DataFetcherAgent
from src.exceptions import BadConfig

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "config", "regulatory_mappings.yaml")


@pytest.fixture(scope="module")
def agent():
    return DataFetcherAgent(CFG, base_dir=ROOT)


def test_lists_reports(agent):
    reps = agent.list_reports()
    assert "rbi_basel_iii_liquidity" in reps
    assert "rbi_kyc_risk_summary" in reps


def test_basel_report_numbers(agent):
    out = agent.run_report("rbi_basel_iii_liquidity")
    assert out["status"] == "OK"
    m = out["metrics"]

    # 8 ACTIVE accounts in the CSV
    assert m["active_account_count"] == 8
    assert m["dormant_account_count"] == 1

    # ACTIVE balances summed (everything except A1005=DORMANT and A1008=CLOSED)
    expected = 15230.50 + 87450.00 + 2100.75 + 500000.00 + 123900.10 + 45.00 + 9800.00 + 67890.55
    assert m["total_active_deposits"] == round(expected, 2)

    # txn totals
    assert m["gross_credit_volume"] == round(5000 + 200 + 850 + 11500, 2)
    assert m["gross_debit_volume"] == round(12000 + 75000 + 2300 + 450, 2)


def test_kyc_report_numbers(agent):
    out = agent.run_report("rbi_kyc_risk_summary")
    m = out["metrics"]
    assert m["high_risk_customers"] == 2
    assert m["medium_risk_customers"] == 4
    assert m["low_risk_customers"] == 4
    assert out["status"] == "OK"


def test_unknown_report_raises(agent):
    with pytest.raises(BadConfig):
        agent.run_report("nope")


def test_partial_when_source_missing(tmp_path):
    # build a deliberately broken config that points to a missing csv
    bad = tmp_path / "cfg.yaml"
    bad.write_text("""
reports:
  demo:
    metrics:
      x:
        source: missing
        field: a
        aggregate: sum
sources:
  missing:
    type: csv
    path: mock_data/does_not_exist.csv
""")
    a = DataFetcherAgent(str(bad), base_dir=ROOT)
    out = a.run_report("demo")
    assert out["status"] == "PARTIAL"
    assert "missing" in out["sources_failed"]
    assert "x" in out["metrics_skipped"]


def test_write_report_creates_file(agent, tmp_path):
    path, _ = agent.write_report("rbi_kyc_risk_summary", str(tmp_path))
    assert os.path.exists(path)
    payload = json.loads(open(path).read())
    assert payload["report"] == "rbi_kyc_risk_summary"
