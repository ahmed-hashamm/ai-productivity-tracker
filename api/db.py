import os
import sqlite3
from fastapi import HTTPException
from modules.paths import default_db_path


def db_path():
    return default_db_path()


def read_conn():
    conn = sqlite3.connect(db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")      # this connection cannot write
    return conn


def write_conn():
    return sqlite3.connect(db_path(), timeout=10)


def get_db():
    if not os.path.exists(db_path()):
        raise HTTPException(
            status_code=503,
            detail="Database not found. Run the tracker or scripts/migrate.py first.",
        )
    conn = read_conn()
    try:
        yield conn
    finally:
        conn.close()

