"""Entry point of the executable. Opens the Bank Reconciler in its own window.

Under the hood it starts server.py on a free local port (chosen at runtime,
so several people can use it at the same time) and shows the UI.
Window strategies, in order:
  1) native window (pywebview + Edge WebView2)
  2) Edge or Chrome in "app" mode (no address bar)
  3) default browser
When the window closes, the program exits.
"""
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

TITLE = "Bank Reconciler"


def setup_logging():
    """Without a console (.exe --noconsole) print has nowhere to go: log to a file."""
    folder = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "BankReconciler"
    folder.mkdir(parents=True, exist_ok=True)
    log = open(folder / "log.txt", "a", encoding="utf-8", buffering=1)
    if sys.stdout is None or getattr(sys, "frozen", False):
        sys.stdout = sys.stderr = log
    print(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} starting ---")
    return folder


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def show_error(msg):
    """Plain message box for when not even the window opens (no tkinter needed)."""
    print("ERROR:", msg)
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, msg, TITLE, 0x10)
        except Exception:
            pass


def find_browser():
    candidates = [
        shutil.which("msedge"), shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def pywebview_window(url):
    """Return True if the window opened and closed normally; False if it could not open."""
    try:
        import webview
        try:
            webview.settings["ALLOW_DOWNLOADS"] = True
        except Exception:
            pass
        webview.create_window(TITLE, url, width=1180, height=860, min_size=(420, 600))
        webview.start(gui="edgechromium")   # do not fall back to legacy IE
        return True
    except Exception as e:
        print("pywebview unavailable:", repr(e))
        return False


def wait_for_close(state):
    """For modes without direct window control: wait until the page stops pinging."""
    start = time.time()
    while True:
        time.sleep(1)
        now = time.time()
        if state["exit_at"] and now > state["exit_at"]:
            return                                   # the page reported it closed
        if now - state["last_ping"] > 300 and now - start > 60:
            return                                   # no ping for 5 minutes


def main():
    setup_logging()
    import server
    from werkzeug.serving import make_server

    port = free_port()
    url = f"http://127.0.0.1:{port}/"
    httpd = make_server("127.0.0.1", port, server.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    print("internal server at", url)
    profile = Path(os.environ.get("TEMP", "/tmp")) / f"reconciler_profile_{port}"

    try:
        if os.environ.get("RECONCILER_NO_WINDOW"):           # used in tests
            print("URL:", url, flush=True)
            wait_for_close(server.state)
        elif pywebview_window(url):
            pass
        else:
            browser = find_browser()
            if browser:
                subprocess.Popen([browser, f"--app={url}", f"--user-data-dir={profile}",
                                  "--window-size=1180,860", "--no-first-run"])
            else:
                import webbrowser
                webbrowser.open(url)
            wait_for_close(server.state)
    except Exception as e:
        show_error(f"Could not open the program window.\n\n{e}")
    finally:
        httpd.shutdown()
        shutil.rmtree(profile, ignore_errors=True)
        os._exit(0)


if __name__ == "__main__":
    main()
