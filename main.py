# from modules.activity_monitor import track_activity
# from modules.clustering_engine import cluster_activities
# import matplotlib.pyplot as plt
# track_activity()  # Press Ctrl+C to stop

# # Test clustering
# df = cluster_activities()
# print("\nClustering Results:")
# print(df[["app", "hour", "cluster"]].head())

# # Optional: Visualize clusters
# plt.scatter(df["hour"], df["cluster"])
# plt.xlabel("Hour of Day")
# plt.ylabel("Cluster")
# plt.title("Activity Clusters by Hour")
# plt.show()
# import tkinter as tk
# from tkinter import ttk
# from modules.activity_monitor import track_activity
# from modules.activity_monitor import get_active_window
# from modules.time_analyzer import categorize_time_usage
# from modules.feedback_system import generate_feedback
# import time
# from threading import Thread

# class ProductivityTrackerApp:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("AI Productivity Tracker")
#         self.root.geometry("800x600")
#         self.setup_ui()
#         self.running = True
#         self.start_activity_monitor()
    
#     def setup_ui(self):
#         # Configure style
#         style = ttk.Style()
#         style.configure("TFrame", background="#f0f0f0")
#         style.configure("TLabel", background="#f0f0f0", font=('Helvetica', 10))
#         style.configure("Header.TLabel", font=('Helvetica', 12, 'bold'))
#         style.configure("TButton", font=('Helvetica', 10))
        
#         # Main container
#         main_frame = ttk.Frame(self.root, padding="10")
#         main_frame.pack(fill=tk.BOTH, expand=True)
        
#         # Activity Monitor Section
#         activity_frame = ttk.LabelFrame(main_frame, text="Current Activity", padding="10")
#         activity_frame.pack(fill=tk.X, pady=5)
        
#         self.current_app_label = ttk.Label(activity_frame, text="No active application detected")
#         self.current_app_label.pack()
        
#         # Time Analysis Section
#         analysis_frame = ttk.LabelFrame(main_frame, text="Time Analysis", padding="10")
#         analysis_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
#         self.time_usage_label = ttk.Label(analysis_frame, text="Collecting data...")
#         self.time_usage_label.pack()
        
#         # Create a treeview for detailed activity breakdown
#         self.tree = ttk.Treeview(analysis_frame, columns=('Category', 'Time'), show='headings')
#         self.tree.heading('Category', text='Category')
#         self.tree.heading('Time', text='Time (minutes)')
#         self.tree.pack(fill=tk.BOTH, expand=True)
        
#         # Feedback Section
#         feedback_frame = ttk.LabelFrame(main_frame, text="Productivity Feedback", padding="10")
#         feedback_frame.pack(fill=tk.BOTH, pady=5)
        
#         self.feedback_text = tk.Text(feedback_frame, height=5, wrap=tk.WORD, font=('Helvetica', 10))
#         self.feedback_text.pack(fill=tk.BOTH)
        
#         # Control buttons
#         button_frame = ttk.Frame(main_frame)
#         button_frame.pack(fill=tk.X, pady=5)
        
#         ttk.Button(button_frame, text="Refresh", command=self.update_data).pack(side=tk.LEFT, padx=5)
#         ttk.Button(button_frame, text="Exit", command=self.on_close).pack(side=tk.RIGHT, padx=5)
        
#         # Initial update
#         self.update_data()
    
#     def start_activity_monitor(self):
#         def monitor_loop():
#             while self.running:
#                 try:
#                     activity = get_active_window()
#                     self.root.after(0, self.update_current_activity, activity)
#                     time.sleep(5)  # Update every 5 seconds
#                 except Exception as e:
#                     print(f"Monitor error: {e}")
#                     time.sleep(10)
        
#         self.monitor_thread = Thread(target=monitor_loop, daemon=True)
#         self.monitor_thread.start()

#     def update_current_activity(self, activity):
#         app_name = activity['app'].replace('.exe', '').title()
#         self.current_app_label.config(
#             text=f"Current App: {app_name}\nWindow: {activity['title'][:50]}...",
#             font=('Helvetica', 10, 'bold')
#         )
    
#     def update_data(self):
#         try:
#             # Force UI update before processing
#             self.time_usage_label.config(text="Refreshing data...")
#             self.root.update_idletasks()
            
#             time_usage = categorize_time_usage()
#             feedback = generate_feedback(time_usage)
            
#             # Update time usage display
#             self.tree.delete(*self.tree.get_children())
#             for category, minutes in time_usage.items():
#                 self.tree.insert('', tk.END, values=(category, f"{minutes:.1f}"))
            
#             # Update feedback
#             self.feedback_text.config(state=tk.NORMAL)
#             self.feedback_text.delete(1.0, tk.END)
#             self.feedback_text.insert(tk.END, "\n".join(feedback))
#             self.feedback_text.config(state=tk.DISABLED)
            
#         except Exception as e:
#             error_msg = f"Refresh error: {str(e)}"
#             print(error_msg)
#             self.feedback_text.config(state=tk.NORMAL)
#             self.feedback_text.delete(1.0, tk.END)
#             self.feedback_text.insert(tk.END, error_msg)
#             self.feedback_text.config(state=tk.DISABLED)
           
    
#     def on_close(self):
#         self.running = False
#         self.root.destroy()

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = ProductivityTrackerApp(root)
#     root.protocol("WM_DELETE_WINDOW", app.on_close)
#     root.mainloop()

import os
import socket
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from threading import Thread
import time
import sqlite3
import urllib.parse
import webbrowser
try:
    import winsound
except ImportError:
    winsound = None
import pandas as pd
from api.analytics import CONTINUOUS_SOCIAL_LIMIT, CONTINUOUS_WORK_LIMIT
from api.auth import ensure_local_api_key
from modules.activity_monitor import get_active_window
from modules.categorizer import categorize
from modules.data_handler import setup_database, save_activity, get_conn
from modules.paths import default_db_path, resource_root
from modules.time_analyzer import categorize_time_usage
from modules.feedback_system import generate_feedback, check_continuous_alerts

API_HOST = "127.0.0.1"
API_PORT = 8000

BG_DARK = "#0b0f17"
SURFACE = "#121826"
SURFACE_ALT = "#182032"
BORDER = "#1e293b"
TEXT_PRIMARY = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
ACCENT = "#3b82f6"
ACCENT_HOVER = "#2563eb"
CAT_COLORS = {
    "Productivity": "#22c55e",
    "Social Media": "#f43f5e",
    "Entertainment": "#f59e0b",
    "Other": "#94a3b8",
}


class ProductivityTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Productivity Tracker")
        self.root.geometry("860x640")
        self.root.minsize(700, 520)
        self.root.configure(bg=BG_DARK)
        icon_path = resource_root() / "dashboard" / "public" / "favicon.ico"
        if icon_path.exists():
            try:
                self.root.iconbitmap(str(icon_path))
            except Exception:
                pass
        self.setup_ui()
        setup_database()
        self.api_key = ensure_local_api_key()
        self.api_server = None
        self.api_proc = None
        self._alerted_categories = set()
        self._alert_popup = None
        self.running = True
        self.last_update = 0
        self.start_api_server()
        self.start_activity_monitor()
        self.update_data()  # Initial data load

    def _make_card(self, parent, title=None):
        card = tk.Frame(
            parent,
            bg=SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        if title:
            tk.Label(
                card,
                text=title.upper(),
                bg=SURFACE,
                fg=TEXT_MUTED,
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w", pady=(0, 8))
        return card

    def _make_button(self, parent, text, command, primary=False):
        bg = ACCENT if primary else SURFACE_ALT
        hover = ACCENT_HOVER if primary else "#243047"
        fg = "#ffffff" if primary else TEXT_PRIMARY
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
            font=("Segoe UI", 9, "bold" if primary else "normal"),
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    def setup_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG_DARK)
        style.configure(
            "Dark.Treeview",
            background=SURFACE,
            foreground=TEXT_PRIMARY,
            fieldbackground=SURFACE,
            borderwidth=0,
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", ACCENT_HOVER)],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=SURFACE_ALT,
            foreground=TEXT_MUTED,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padding=(8, 6),
        )
        style.map("Dark.Treeview.Heading", background=[("active", SURFACE_ALT)])
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=SURFACE_ALT,
            troughcolor=SURFACE,
            borderwidth=0,
            arrowcolor=TEXT_MUTED,
        )

        main_frame = tk.Frame(self.root, bg=BG_DARK, padx=18, pady=16)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header Bar
        header = tk.Frame(main_frame, bg=BG_DARK)
        header.pack(fill=tk.X, pady=(0, 12))

        title_col = tk.Frame(header, bg=BG_DARK)
        title_col.pack(side=tk.LEFT)
        tk.Label(
            title_col,
            text="AI Productivity Tracker",
            bg=BG_DARK,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="● Monitoring live · 5s sampling",
            bg=BG_DARK,
            fg="#22c55e",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        self._make_button(
            header, "Open Dashboard", self.open_dashboard, primary=True
        ).pack(side=tk.RIGHT, pady=4)

        # Current Activity Card
        current_card = self._make_card(main_frame, "Current Focus")
        current_card.pack(fill=tk.X, pady=(0, 10))

        activity_row = tk.Frame(current_card, bg=SURFACE)
        activity_row.pack(fill=tk.X)

        left_info = tk.Frame(activity_row, bg=SURFACE)
        left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.current_app_var = tk.StringVar(value="Detecting active application...")
        tk.Label(
            left_info,
            textvariable=self.current_app_var,
            bg=SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            justify="left",
        ).pack(anchor="w")

        self.current_title_var = tk.StringVar(value="")
        tk.Label(
            left_info,
            textvariable=self.current_title_var,
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Consolas", 9),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        right_badges = tk.Frame(activity_row, bg=SURFACE)
        right_badges.pack(side=tk.RIGHT, padx=(12, 0))

        self.cat_badge = tk.Label(
            right_badges,
            text="Other",
            bg=SURFACE_ALT,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=4,
        )
        self.cat_badge.pack(anchor="e")

        self.streak_var = tk.StringVar(value="")
        tk.Label(
            right_badges,
            textvariable=self.streak_var,
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Consolas", 8),
        ).pack(anchor="e", pady=(4, 0))

        # Time Analysis Card
        analysis_card = self._make_card(main_frame, "Time Analysis (Last 24 Hours)")
        analysis_card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        tree_wrap = tk.Frame(analysis_card, bg=SURFACE)
        tree_wrap.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(
            tree_wrap,
            columns=("Category", "Time", "Share"),
            show="headings",
            height=5,
            style="Dark.Treeview",
        )
        self.tree.heading("Category", text="Category", anchor="w")
        self.tree.heading("Time", text="Duration", anchor="e")
        self.tree.heading("Share", text="Share", anchor="e")
        self.tree.column("Category", width=260, anchor="w")
        self.tree.column("Time", width=130, anchor="e")
        self.tree.column("Share", width=90, anchor="e")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(
            tree_wrap,
            orient="vertical",
            command=self.tree.yview,
            style="Dark.Vertical.TScrollbar",
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Feedback Card
        feedback_card = self._make_card(main_frame, "Productivity Feedback")
        feedback_card.pack(fill=tk.X, pady=(0, 10))

        self.feedback_text = tk.Text(
            feedback_card,
            height=4,
            wrap=tk.WORD,
            bg=SURFACE,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief=tk.FLAT,
            bd=0,
            font=("Segoe UI", 10),
            padx=2,
            pady=2,
        )
        self.feedback_text.pack(fill=tk.BOTH)

        # Control Buttons
        button_frame = tk.Frame(main_frame, bg=BG_DARK)
        button_frame.pack(fill=tk.X, pady=(2, 8))

        self._make_button(button_frame, "Refresh Data", self.force_refresh).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self._make_button(button_frame, "View Raw Data", self.show_raw_data).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self._make_button(button_frame, "Copy API Key", self.copy_api_key).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self._make_button(button_frame, "Exit", self.on_close).pack(side=tk.RIGHT)

        # Status Bar
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(
            main_frame,
            textvariable=self.status_var,
            bg=BG_DARK,
            fg=TEXT_MUTED,
            font=("Consolas", 8),
            anchor="w",
        ).pack(fill=tk.X)

    def _port_open(self, host, port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.3)
            return s.connect_ex((host, port)) == 0

    def start_api_server(self):
        """Start the local FastAPI + dashboard server if not already running."""
        if self._port_open(API_HOST, API_PORT):
            return
        try:
            import uvicorn
            config = uvicorn.Config(
                "api.main:app", host=API_HOST, port=API_PORT, log_level="warning",
                log_config=None
            )
            self.api_server = uvicorn.Server(config)
            self.api_thread = Thread(target=self.api_server.run, daemon=True)
            self.api_thread.start()
        except ImportError:
            venv_py = Path(__file__).resolve().parent / ".venv" / "Scripts" / "python.exe"
            py = str(venv_py) if venv_py.exists() else sys.executable
            env = {**os.environ, "TRACKER_API_KEY": self.api_key}
            self.api_proc = subprocess.Popen(
                [py, "-m", "uvicorn", "api.main:app", "--host", API_HOST, "--port", str(API_PORT)],
                env=env,
            )

    def open_dashboard(self):
        """Open the local web dashboard and pass the API key via URL fragment."""
        dist_dir = resource_root() / "dashboard" / "dist"
        if dist_dir.is_dir():
            url = f"http://{API_HOST}:{API_PORT}/#key={urllib.parse.quote(self.api_key)}"
        else:
            url = f"http://{API_HOST}:{API_PORT}/docs"
        webbrowser.open(url)
        self.status_var.set(f"Dashboard opened at http://{API_HOST}:{API_PORT}/")

    def copy_api_key(self):
        """Copy the local API key to the clipboard."""
        self.root.clipboard_clear()
        self.root.clipboard_append(self.api_key)
        self.status_var.set("API key copied to clipboard.")
    
    def start_activity_monitor(self):
        """Start the background activity monitoring thread"""
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        self.status_var.set("Monitoring started...")
    
    def _monitor_loop(self):
        """Background thread for monitoring active window"""
        while self.running:
            try:
                activity = get_active_window()
                if activity:
                    self._save_activity(activity)
                    cat, streak_min = self._check_desktop_alerts()
                    self.root.after(0, self._update_current_activity, activity, cat, streak_min)

                # Auto-refresh every 5 minutes
                if time.time() - self.last_update > 300:
                    self.root.after(0, self.update_data)

                time.sleep(5)
            except Exception as e:
                print(f"Monitoring error: {e}")
                self.status_var.set(f"Error: {str(e)}")
                time.sleep(10)

    def _save_activity(self, activity):
        """Save activity to database"""
        try:
            save_activity(activity)
        except Exception as e:
            print(f"Database error: {e}")

    def _check_desktop_alerts(self):
        """Trigger a desktop popup when continuous social media or work exceeds its limit."""
        cat, minutes, alerts = check_continuous_alerts(get_conn())
        for alerted_cat in list(self._alerted_categories):
            limit = CONTINUOUS_SOCIAL_LIMIT if alerted_cat == "Social Media" else CONTINUOUS_WORK_LIMIT
            if alerted_cat != cat or minutes < limit:
                self._alerted_categories.discard(alerted_cat)
        for alert in alerts:
            if alert["category"] not in self._alerted_categories:
                self._alerted_categories.add(alert["category"])
                self.root.after(0, self.show_desktop_alert, alert)
        return cat, minutes

    def show_desktop_alert(self, alert):
        """Display an always-on-top desktop alert popup without blocking the tracker."""
        if winsound is not None:
            try:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except Exception:
                pass

        if self._alert_popup is not None and self._alert_popup.winfo_exists():
            self._alert_popup.destroy()

        popup = tk.Toplevel(self.root)
        self._alert_popup = popup
        popup.title(alert.get("title", "Productivity Alert"))
        popup.configure(bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        popup.attributes("-topmost", True)
        popup.resizable(False, False)

        accent = "#f43f5e" if alert.get("type") == "exceeded" else ACCENT
        tk.Frame(popup, bg=accent, height=4).pack(fill=tk.X)

        frame = tk.Frame(popup, bg=SURFACE, padx=18, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            frame,
            text=alert.get("title", "Alert"),
            font=("Segoe UI", 12, "bold"),
            fg=accent,
            bg=SURFACE,
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            frame,
            text=alert["message"],
            font=("Segoe UI", 10),
            fg=TEXT_PRIMARY,
            wraplength=340,
            justify="left",
            bg=SURFACE,
        ).pack(anchor="w", pady=(0, 14))

        self._make_button(frame, "Dismiss", popup.destroy, primary=True).pack(anchor="e")

        popup.update_idletasks()
        w, h = popup.winfo_width(), popup.winfo_height()
        x = max(0, popup.winfo_screenwidth() - w - 24)
        y = max(0, popup.winfo_screenheight() - h - 64)
        popup.geometry(f"+{x}+{y}")
        popup.lift()

    def _update_current_activity(self, activity, cat=None, streak_min=0.0):
        """Update the current activity display"""
        app_name = activity['app'].replace('.exe', '').title()
        raw_title = activity.get('title') or ""
        window_title = raw_title[:64] + ('...' if len(raw_title) > 64 else '')
        resolved_cat = cat or categorize(activity['app'], raw_title)
        cat_color = CAT_COLORS.get(resolved_cat, TEXT_MUTED)
        self.current_app_var.set(app_name)
        self.current_title_var.set(window_title or activity['app'])
        self.cat_badge.configure(text=resolved_cat, fg=cat_color)
        self.streak_var.set(f"{streak_min:.1f}m streak" if streak_min > 0 else "")
    
    def force_refresh(self):
        """Force a complete data refresh"""
        self.status_var.set("Refreshing data...")
        self.update_data()
    
    def update_data(self):
        """Refresh all the data displays"""
        try:
            # Show loading state
            for item in self.tree.get_children():
                self.tree.delete(item)
            self.tree.insert('', tk.END, values=("Loading data...", ""))
            self.feedback_text.config(state=tk.NORMAL)
            self.feedback_text.delete(1.0, tk.END)
            self.feedback_text.insert(tk.END, "Refreshing data...")
            self.feedback_text.config(state=tk.DISABLED)
            self.root.update_idletasks()
            
            # Force database connection close and reopen
            try:
                conn = sqlite3.connect(default_db_path())
                conn.close()
            except:
                pass
            
            # Get fresh data with timestamp
            start_time = time.time()
            time_usage = categorize_time_usage()
            feedback = generate_feedback(time_usage)
            processing_time = time.time() - start_time
            
            # Update time analysis treeview
            self.tree.delete(*self.tree.get_children())
            if not time_usage:
                self.tree.insert('', tk.END, values=("No activity data found", "", ""))
            else:
                total_min = sum(v for v in time_usage.values() if isinstance(v, (int, float))) or 1
                for category, minutes in sorted(time_usage.items(), key=lambda x: x[1], reverse=True):
                    share = f"{round(minutes / total_min * 100)}%"
                    self.tree.insert('', tk.END, values=(category, f"{minutes:.1f} min", share))
            
            # Update feedback
            self.update_feedback_display(feedback)
            
            # Update status
            self.last_update = time.time()
            self.status_var.set(f"Last updated: {time.strftime('%H:%M:%S')} | Processed in {processing_time:.2f}s")
            
        except Exception as e:
            error_msg = f"Error refreshing data: {str(e)}"
            print(error_msg)
            self.status_var.set(error_msg)
            self.update_feedback_display([error_msg])
    
    def update_feedback_display(self, messages):
        """Update the feedback text widget"""
        self.feedback_text.config(state=tk.NORMAL)
        self.feedback_text.delete(1.0, tk.END)
        
        if messages:
            for msg in messages:
                self.feedback_text.insert(tk.END, msg + "\n")
                
                # Color coding
                if "⚠️" in msg:
                    self.feedback_text.tag_add('warning', tk.END + "-%dc" % (len(msg)+1), tk.END)
                    self.feedback_text.tag_config('warning', foreground='#fbbf24')
                elif "✅" in msg or "🚀" in msg:
                    self.feedback_text.tag_add('positive', tk.END + "-%dc" % (len(msg)+1), tk.END)
                    self.feedback_text.tag_config('positive', foreground='#4ade80')
        
        self.feedback_text.config(state=tk.DISABLED)
    
    def show_raw_data(self):
        """Display raw data in a new window"""
        try:
            conn = sqlite3.connect(default_db_path())
            df = pd.read_sql("SELECT * FROM activities ORDER BY timestamp DESC LIMIT 100", conn)
            conn.close()
            
            # Create new window
            data_window = tk.Toplevel(self.root)
            data_window.title("Raw Activity Data")
            data_window.geometry("1000x420")
            data_window.configure(bg=BG_DARK)

            text_widget = tk.Text(
                data_window,
                wrap=tk.NONE,
                bg=SURFACE,
                fg=TEXT_PRIMARY,
                relief=tk.FLAT,
                font=("Consolas", 9),
                padx=10,
                pady=10,
            )
            text_widget.pack(fill=tk.BOTH, expand=True)
            
            # Add data
            text_widget.insert(tk.END, df.to_string())
            text_widget.config(state=tk.DISABLED)
            
            # Add scrollbars
            y_scroll = ttk.Scrollbar(data_window, orient=tk.VERTICAL, command=text_widget.yview)
            x_scroll = ttk.Scrollbar(data_window, orient=tk.HORIZONTAL, command=text_widget.xview)
            text_widget.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
            y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
            x_scroll.pack(side=tk.BOTTOM, fill=tk.X)
            
        except Exception as e:
            self.status_var.set(f"Error showing data: {str(e)}")
    
    def on_close(self):
        """Clean up when closing the window"""
        self.running = False
        if self.api_server is not None:
            self.api_server.should_exit = True
        if self.api_proc is not None and self.api_proc.poll() is None:
            self.api_proc.terminate()
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=1)
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ProductivityTrackerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()