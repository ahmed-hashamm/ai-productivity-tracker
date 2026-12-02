import psutil
import time
import win32gui
import win32process
from modules.data_handler import setup_database, save_activity


def get_active_window():
    try:
        window = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(window)
        _, process_id = win32process.GetWindowThreadProcessId(window)
        if not process_id:
            return None
        process_name = psutil.Process(process_id).name()
        return {"timestamp": time.time(), "app": process_name, "title": title}
    except Exception:          # process closed, access denied, no focused window
        return None


def track_activity(interval=5):
    setup_database()
    while True:
        activity = get_active_window()
        if activity:
            print(f"Currently using: {activity['app']} - {activity['title']}")
            save_activity(activity)
        time.sleep(interval)