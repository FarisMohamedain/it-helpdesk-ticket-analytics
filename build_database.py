from pathlib import Path
import sqlite3
import pandas as pd

DATA_DIR = Path("data")
CSV_PATH = DATA_DIR / "tickets.csv"
DB_PATH = DATA_DIR / "helpdesk.db"

if not CSV_PATH.exists():
    raise FileNotFoundError("Run generate_data.py first to create data/tickets.csv.")

df = pd.read_csv(CSV_PATH)

with sqlite3.connect(DB_PATH) as conn:
    df.to_sql("tickets", conn, if_exists="replace", index=False)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_department
        ON tickets(department)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_status
        ON tickets(status)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_priority
        ON tickets(priority)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_category
        ON tickets(issue_category)
    """)

print(f"Created {DB_PATH}.")
