from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
con = sqlite3.connect(ROOT / "cryptowatch.db")
sql = (ROOT / "queries.sql").read_text(encoding="utf-8")
for i, statement in enumerate((s.strip() for s in sql.split(";")), 1):
    if not statement:
        continue
    try:
        rows = con.execute(statement).fetchall()
        print(f"\nQUERY {i}: {len(rows)} rows")
        for row in rows[:5]: print(row)
    except Exception as exc:
        print(f"\nQUERY {i} ERROR: {exc}")
con.close()
