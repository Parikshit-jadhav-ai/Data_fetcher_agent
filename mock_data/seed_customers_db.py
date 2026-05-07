"""
Seeds a small SQLite db that pretends to be a customer master from
the bank's data warehouse. Run once before the demo.
"""
import sqlite3
import os

HERE = os.path.dirname(__file__)
DB = os.path.join(HERE, "customers.db")

rows = [
    ("C501", "Anita Rao",       "INDIVIDUAL", "LOW",    "2019-04-10"),
    ("C502", "Mehta Traders",   "BUSINESS",   "MEDIUM", "2020-11-01"),
    ("C503", "Rohit Kumar",     "INDIVIDUAL", "LOW",    "2021-01-20"),
    ("C504", "Sharma & Sons",   "BUSINESS",   "HIGH",   "2018-06-12"),
    ("C505", "Priya Nair",      "INDIVIDUAL", "LOW",    "2022-08-25"),
    ("C506", "Iyer Logistics",  "BUSINESS",   "MEDIUM", "2017-09-05"),
    ("C507", "Dev Patel",       "INDIVIDUAL", "LOW",    "2023-02-15"),
    ("C508", "Old Co Pvt Ltd",  "BUSINESS",   "HIGH",   "2019-12-01"),
    ("C509", "Sanya Gupta",     "INDIVIDUAL", "MEDIUM", "2024-03-10"),
    ("C510", "Capital Stores",  "BUSINESS",   "MEDIUM", "2021-07-01"),
]

if os.path.exists(DB):
    os.remove(DB)

con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("""
    CREATE TABLE customers (
        cust_id      TEXT PRIMARY KEY,
        full_name    TEXT,
        cust_type    TEXT,
        kyc_risk     TEXT,
        onboarded_on TEXT
    )
""")
cur.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", rows)
con.commit()
con.close()
print(f"seeded {len(rows)} customers -> {DB}")
