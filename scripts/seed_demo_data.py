import os
import random
import sqlite3
import sys
import time

sys.path.insert(0, ".")
from modules.categorizer import categorize

DB = "data/demo.db"
random.seed(42)
if os.path.exists(DB):
    os.remove(DB)

conn = sqlite3.connect(DB)
conn.execute("PRAGMA journal_mode=WAL")
conn.execute(
    """CREATE TABLE activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp REAL, app TEXT, title TEXT, category TEXT)"""
)
conn.execute("CREATE INDEX idx_act_ts ON activities(timestamp)")
conn.execute("CREATE INDEX idx_act_app ON activities(app)")
conn.execute("CREATE TABLE category_rules (app TEXT PRIMARY KEY, category TEXT NOT NULL)")

now = time.time()
midnight = now - (now % 86400)        # UTC midnight is close enough for demo data
DAYS = 14

rows = []
for d in range(DAYS - 1, -1, -1):
    social = 1 + (DAYS - 1 - d) * 0.2       # social-media weight rises over the two weeks
    choices = [
        ("code.exe", "analytics.py - Visual Studio Code", 5),
        ("winword.exe", "Report.docx - Word", 1.5),
        ("chrome.exe", "GitHub - tracker - Google Chrome", 2),
        ("chrome.exe", "Stack Overflow - Google Chrome", 1),
        ("chrome.exe", "Instagram - Google Chrome", social),
        ("chrome.exe", "YouTube - Google Chrome", 1.5),
        ("spotify.exe", "Spotify", 1),
        ("whatsapp.exe", "WhatsApp", social * 0.5),
        ("notepad.exe", "notes.txt - Notepad", 0.5),
    ]
    weights = [c[2] for c in choices]
    ts = midnight - d * 86400 + 9 * 3600     # start around 09:00
    end = ts + 7 * 3600                      # about 7 hours of tracking per day
    while ts < end and ts < now:
        app, title, _ = random.choices(choices, weights=weights)[0]
        for _ in range(random.randint(5, 40) * 12):        # 5 to 40 minutes at 5 s per sample
            if ts >= now:
                break
            rows.append((ts, app, title, categorize(app, title)))
            ts += 5

conn.executemany(
    "INSERT INTO activities(timestamp, app, title, category) VALUES (?, ?, ?, ?)",
    rows,
)
conn.commit()
conn.close()
print(f"Created {DB} with {len(rows)} rows.")

