import sqlite3

conn = sqlite3.connect("data/productivity.db")
conn.execute("PRAGMA journal_mode=WAL")    # persistent; lets the API read while the tracker writes
conn.execute("""
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL, app TEXT, title TEXT, category TEXT
)""")
try:
    conn.execute("ALTER TABLE activities ADD COLUMN category TEXT")
except sqlite3.OperationalError:
    pass                                    # column already exists
conn.execute("CREATE INDEX IF NOT EXISTS idx_act_ts  ON activities(timestamp)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_act_app ON activities(app)")
conn.execute("""
CREATE TABLE IF NOT EXISTS category_rules (   -- manual overrides made from the dashboard
    app TEXT PRIMARY KEY,
    category TEXT NOT NULL
)""")
conn.commit()
conn.close()
print("Migration done.")

