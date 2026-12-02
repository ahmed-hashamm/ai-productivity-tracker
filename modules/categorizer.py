APP_CATEGORIES = {
    "Productivity": {
        "code.exe",
        "pycharm.exe",
        "pycharm64.exe",
        "winword.exe",
        "excel.exe",
        "powerpnt.exe",
        "windowsterminal.exe",
        "notepad.exe",
    },
    "Entertainment": {"spotify.exe", "vlc.exe", "netflix.exe"},
    "Social Media": {"whatsapp.exe", "telegram.exe", "discord.exe"},
}

BROWSERS = {"chrome.exe", "msedge.exe", "firefox.exe", "opera.exe", "brave.exe"}

# checked in this order against the lowercase window title
TITLE_KEYWORDS = [
    ("Social Media", ["facebook", "instagram", "twitter", "tiktok", "reddit", "snapchat", "whatsapp"]),
    ("Entertainment", ["youtube", "netflix", "twitch", "prime video"]),
    (
        "Productivity",
        [
            "github",
            "stack overflow",
            "stackoverflow",
            "google docs",
            "notion",
            "leetcode",
            "chatgpt",
            "claude",
            "w3schools",
            "documentation",
        ],
    ),
]


def categorize(app, title):
    name = (app or "").lower()
    text = (title or "").lower()
    if name in BROWSERS:
        for category, words in TITLE_KEYWORDS:
            if any(w in text for w in words):
                return category
        return "Other"
    for category, apps in APP_CATEGORIES.items():
        if name in apps:
            return category
    return "Other"

