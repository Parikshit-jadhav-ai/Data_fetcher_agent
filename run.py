"""
Entry point for the Data Fetcher Agent.

Usage:
    python run.py                      # run all configured reports
    python run.py rbi_kyc_risk_summary # run a specific report by name
"""
import os
import sys
import json

from src.agent import DataFetcherAgent

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(ROOT, "config", "regulatory_mappings.yaml")
OUT = os.path.join(ROOT, "output")


def main(argv):
    # make sure the sqlite mock exists - safe to re-run
    db = os.path.join(ROOT, "mock_data", "customers.db")
    if not os.path.exists(db):
        import subprocess
        subprocess.check_call([sys.executable, os.path.join(ROOT, "mock_data", "seed_customers_db.py")])

    agent = DataFetcherAgent(CFG, base_dir=ROOT)
    targets = argv[1:] or agent.list_reports()

    for r in targets:
        path, result = agent.write_report(r, OUT)
        print("\n----", r, "----")
        print(json.dumps(result, indent=2))
        print("saved ->", path)


if __name__ == "__main__":
    main(sys.argv)
