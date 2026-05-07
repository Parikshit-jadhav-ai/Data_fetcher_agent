import os
import sys
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

db = os.path.join(ROOT, "mock_data", "customers.db")
if not os.path.exists(db):
    subprocess.check_call([sys.executable, os.path.join(ROOT, "mock_data", "seed_customers_db.py")])
