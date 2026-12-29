"""Local web service: serves the UI (the "web" folder) and calls processing.py.
Nothing leaves the computer.

In normal use, app.py (the .exe) starts this and opens the window.
For development:  python src/server.py   (opens in the browser)
"""
import os
import sys
import tempfile
import threading
import time
import uuid
import webbrowser
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, send_file, send_from_directory

from config import (BANKS, COMPANIES, CATEGORIES, LOOKUP_PATH,
                    GENERIC_DESCRIPTIONS, ONE_OFF_CATEGORIES)
from processing import (PROCESSORS, OUT_DATE, OUT_DESCRIPTION, OUT_TYPE,
                        OUT_CATEGORY, OUT_AMOUNT)

FROZEN = getattr(sys, "frozen", False)                # True inside the .exe
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
WEB_DIR = BASE / "web"
if not WEB_DIR.exists():              # development: "web" sits next to "src"
    WEB_DIR = BASE.parent / "web"

# Where the reports go. In the .exe each user writes to Documents\Actuals.
if FROZEN:
    OUTPUT_DIR = Path.home() / "Documents" / "Actuals"
else:
    OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
UPLOAD_DIR = Path(tempfile.gettempdir()) / "reconciler_uploads"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# remove uploaded statements older than one day
for _p in UPLOAD_DIR.iterdir():
    try:
        if time.time() - _p.stat().st_mtime > 86400:
            for _f in _p.glob("*"):
                _f.unlink()
            _p.rmdir()
    except OSError:
        pass

# app.py reads this to know whether the window is still open
state = {"last_ping": time.time(), "exit_at": None}

app = Flask(__name__, static_folder=None)
lock = threading.Lock()   # one run at a time (it writes the lookup table)


# ---------------------------------------------------------------- helpers

class PendingQuestion(Exception):
    """Raised when processing needs a category that has not been answered yet."""
    def __init__(self, description, amount, date):
        super().__init__(description)
        self.description, self.amount, self.date = description, amount, date


def as_text(v):
    if v is None or (not isinstance(v, str) and pd.isna(v)):
        return ""
    if hasattr(v, "strftime"):
        return v.strftime("%Y-%m-%d")
    return str(v)


def make_chooser(answers):
    """Return a replacement for the tkinter dialog.

    Processing always asks its questions in the same order, so the k-th
    question gets the k-th answer. When the answers run out, the next
    question is raised as PendingQuestion and sent to the browser. The
    browser then re-submits the whole list with one more answer.
    """
    queue = iter(answers)

    def choose(description, amount, date, categories):
        try:
            category = next(queue)
        except StopIteration:
            raise PendingQuestion(description, amount, date)
        return {"category": category, "cancelled": False}

    return choose


def read_lookup():
    return pd.read_excel(LOOKUP_PATH)


def summarize(path):
    df = pd.read_excel(path)
    df[OUT_CATEGORY] = df[OUT_CATEGORY].fillna("")
    amounts = pd.to_numeric(df[OUT_AMOUNT], errors="coerce").fillna(0)
    by_category = (amounts.groupby(df[OUT_CATEGORY].replace("", "Uncategorized"))
                   .sum().sort_values(key=abs, ascending=False))
    rows = [{
        "date": as_text(r[OUT_DATE]),
        "description": as_text(r[OUT_DESCRIPTION]),
        "type": as_text(r[OUT_TYPE]),
        "category": as_text(r[OUT_CATEGORY]),
        "amount": float(v),
    } for (_, r), v in zip(df.iterrows(), amounts)]
    return {
        "file": path.name,
        "total": len(df),
        "inflows": float(amounts[amounts > 0].sum()),
        "outflows": float(amounts[amounts <= 0].sum()),
        "by_category": [{"category": c, "amount": float(v)}
                        for c, v in by_category.items()],
        "rows": rows,
    }


# ----------------------------------------------------------------- routes

@app.get("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")


@app.get("/api/config")
def get_config():
    try:
        count = len(read_lookup())
    except Exception:
        count = None
    return jsonify({
        "banks": BANKS,
        "companies": COMPANIES,
        "categories": CATEGORIES,
        "one_off_categories": ONE_OFF_CATEGORIES,
        "lookup_count": count,
        "lookup_path": str(LOOKUP_PATH),
        "output_dir": str(OUTPUT_DIR),
    })


@app.get("/api/ping")
def ping():
    state["last_ping"], state["exit_at"] = time.time(), None
    return jsonify({"ok": True})


@app.post("/api/exit")
def exit_app():
    # the page reports when it closes; if it does not ping again in ~4 s, the app exits
    state["exit_at"] = time.time() + 4
    return ("", 204)


@app.post("/api/open-folder")
def open_folder():
    try:
        if os.name == "nt":
            os.startfile(OUTPUT_DIR)
        else:
            import subprocess
            subprocess.Popen(["xdg-open", str(OUTPUT_DIR)])
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "ok"})


@app.post("/api/statement")
def upload_statement():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify({"status": "error", "message": "No file uploaded."}), 400
    token = uuid.uuid4().hex
    folder = UPLOAD_DIR / token
    folder.mkdir()
    f.save(folder / ("statement" + Path(f.filename).suffix.lower()))
    return jsonify({"status": "ok", "token": token, "name": f.filename})


@app.post("/api/process")
def process():
    d = request.get_json(force=True)
    bank, company = d.get("bank"), d.get("company")
    answers = d.get("answers", [])
    token = str(d.get("token", ""))

    if bank not in PROCESSORS or company not in COMPANIES:
        return jsonify({"status": "error", "message": "Invalid bank or company."}), 400
    if any(a not in CATEGORIES for a in answers):
        return jsonify({"status": "error", "message": "Invalid category."}), 400
    folder = UPLOAD_DIR / Path(token).name
    found = list(folder.glob("statement.*")) if folder.is_dir() else []
    if not found:
        return jsonify({"status": "error",
                        "message": "Statement not found. Please upload the file again."}), 400

    with lock:
        try:
            path = PROCESSORS[bank](
                str(found[0]), company, bank, read_lookup(),
                choose=make_chooser(answers), output_dir=OUTPUT_DIR,
            )
        except PendingQuestion as q:
            generic = any(t in str(q.description) for t in GENERIC_DESCRIPTIONS)
            return jsonify({
                "status": "question",
                "answered": len(answers),
                "question": {
                    "description": as_text(q.description),
                    "amount": float(q.amount) if not pd.isna(q.amount) else 0.0,
                    "date": as_text(q.date),
                    "generic": generic,
                },
            })
        except PermissionError as e:
            return jsonify({"status": "error", "message":
                "Could not write a file. Close the lookup spreadsheet or the report "
                f"in Excel and try again. ({e})"}), 500
        except Exception as e:
            hint = ""
            if isinstance(e, (KeyError, ValueError, IndexError)):
                hint = " Check that the selected bank matches the statement."
            return jsonify({"status": "error",
                            "message": f"{type(e).__name__}: {e}.{hint}"}), 500

    result = summarize(Path(path))
    result["status"] = "done"
    result["lookup_count"] = len(read_lookup())
    return jsonify(result)


@app.get("/api/download/<name>")
def download(name):
    return send_from_directory(OUTPUT_DIR, Path(name).name, as_attachment=True)


@app.get("/api/lookup")
def download_lookup():
    return send_file(LOOKUP_PATH, as_attachment=True,
                     download_name="category_lookup.xlsx")


if __name__ == "__main__":
    port = 5000
    url = f"http://127.0.0.1:{port}"
    print(f"Bank Reconciler running at {url}  (close this window to stop)")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False)
