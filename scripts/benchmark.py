import os
import random
import sqlite3
import time

DB = "bench.db"
if os.path.exists(DB):
    os.remove(DB)
c = sqlite3.connect(DB)
c.execute(
    "CREATE TABLE activities (id INTEGER PRIMARY KEY, timestamp REAL, app TEXT, title TEXT, category TEXT)"
)
apps = [f"app{i}.exe" for i in range(40)]
cats = ["Productivity", "Social Media", "Entertainment", "Other"]
now = time.time()
c.executemany(
    "INSERT INTO activities(timestamp, app, title, category) VALUES (?, ?, NULL, ?)",
    ((now - i * 5, random.choice(apps), random.choice(cats)) for i in range(1_000_000)),
)
c.commit()

QUERY = "SELECT category, COUNT(*) FROM activities WHERE timestamp >= ? GROUP BY category"
since = now - 7 * 86400


def timed():
    t = time.perf_counter()
    c.execute(QUERY, (since,)).fetchall()
    return (time.perf_counter() - t) * 1000


print("Before index:", round(timed(), 1), "ms")
print(c.execute("EXPLAIN QUERY PLAN " + QUERY, (since,)).fetchall())
c.execute("CREATE INDEX idx_act_ts ON activities(timestamp)")
print("After index: ", round(timed(), 1), "ms")
print(c.execute("EXPLAIN QUERY PLAN " + QUERY, (since,)).fetchall())
c.close()

