import os
import sqlite3
from modules.categorizer import categorize
from modules.paths import default_db_path

_conn = None


def get_conn():
    global _conn
    if _conn is None:
        db_file = default_db_path()
        os.makedirs(os.path.dirname(db_file) or ".", exist_ok=True)
        _conn = sqlite3.connect(db_file, check_same_thread=False)
        _conn.execute("PRAGMA journal_mode=WAL")
    return _conn


def setup_database():
    conn = get_conn()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp REAL,
        app TEXT,
        title TEXT,
        category TEXT
    )""")
    try:
        conn.execute("ALTER TABLE activities ADD COLUMN category TEXT")
    except sqlite3.OperationalError:
        pass
    conn.execute("CREATE INDEX IF NOT EXISTS idx_act_ts  ON activities(timestamp)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_act_app ON activities(app)")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS category_rules (
        app TEXT PRIMARY KEY,
        category TEXT NOT NULL
    )""")
    conn.commit()


def save_activity(activity):
    conn = get_conn()
    conn.execute(
        "INSERT INTO activities (timestamp, app, title, category) VALUES (?, ?, ?, ?)",
        (
            activity["timestamp"],
            activity["app"],
            activity["title"],
            categorize(activity["app"], activity["title"]),
        ),
    )
    conn.commit()