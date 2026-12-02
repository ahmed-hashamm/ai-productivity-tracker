import sqlite3
import sys

sys.path.insert(0, ".")                     # run from the project root
from modules.categorizer import categorize

where = "" if "--all" in sys.argv else "WHERE category IS NULL"
conn = sqlite3.connect("data/productivity.db")
rows = conn.execute(f"SELECT id, app, title FROM activities {where}").fetchall()
conn.executemany(
    "UPDATE activities SET category = ? WHERE id = ?",
    ((categorize(app, title), i) for i, app, title in rows),
)
conn.commit()
conn.close()
print(f"{len(rows)} rows categorized.")

