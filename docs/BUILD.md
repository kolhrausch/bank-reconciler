# Building the Windows executable

How to rebuild `BankReconciler.exe` after changing the code.

> Use **CMD**, not PowerShell: the commands below use `^` for line continuation and `%PYTHON%` variables, which are CMD syntax.

## 1. Open CMD in the project folder

```cmd
cd /d "C:\path\to\bank-reconciler"
```

The folder must contain `src\`, `web\`, `requirements.txt` and `build_exe.bat`.

## 2. Set the Python path

If `python` is on your PATH, you can skip this step and use `python` instead of `"%PYTHON%"` below. Otherwise, run once per CMD session:

```cmd
set "PYTHON=C:\path\to\python.exe"
"%PYTHON%" --version
```

## 3. Install the dependencies

```cmd
"%PYTHON%" -m pip install -r requirements.txt
"%PYTHON%" -c "import pandas, openpyxl, flask, webview, PyInstaller; print('ok')"
```

## 4. Test before building

```cmd
"%PYTHON%" src\app.py
```

The window should open. Process a statement and check the result. Anything that fails here would fail in the `.exe` too.

Also review `src\config.py`: the companies, tax IDs and rules are **embedded** in the `.exe`. Set `LOOKUP_PATH` (environment variable or `config.py`) to the lookup spreadsheet the users should share.

## 5. Close the old executable

Windows will not overwrite a running `.exe`.

## 6. Build

```cmd
"%PYTHON%" -m PyInstaller --noconfirm --clean --onefile --noconsole ^
  --name BankReconciler ^
  --paths src ^
  --add-data "web;web" ^
  --hidden-import openpyxl ^
  --collect-all webview ^
  --exclude-module tkinter ^
  src\app.py
```

The result is `dist\BankReconciler.exe`.

| Option | Purpose |
|---|---|
| `--onefile` | single `.exe` file |
| `--noconsole` | no black console window |
| `--paths src` | lets PyInstaller find `server.py`, `processing.py`, `config.py` |
| `--add-data "web;web"` | bundles the UI inside the `.exe` |
| `--hidden-import openpyxl` | makes sure Excel read/write is included |
| `--collect-all webview` | includes the window library (pywebview) |
| `--exclude-module tkinter` | drops tkinter (only used by the legacy flow), making the `.exe` smaller |

`build_exe.bat` does the same using `python` from the PATH.

## 7. Test the executable

Double-click `dist\BankReconciler.exe`. If it closes by itself or never opens, check the log at `%LOCALAPPDATA%\BankReconciler\log.txt`; the last lines usually show the reason.

## 8. Share it

Copy the `.exe` to a shared folder. Each user runs it from there; reports are written to their own `Documents\Actuals`, and the lookup table is read and updated at `LOOKUP_PATH`.

## When to rebuild

- Any change in `src\` or `web\index.html`.
- Any change to companies, tax IDs or rules in `config.py`.

Editing the lookup spreadsheet itself does **not** require a rebuild.

## Troubleshooting

**`No module named ...`** — the dependencies are not installed for the Python in `%PYTHON%`. Repeat step 3.

**`pythonnet` / `pywebview` fails to install** — pywebview relies on pythonnet on Windows, which may lag behind the newest Python releases. Use Python 3.12 in a virtual environment:

```cmd
py -3.12 -m venv .venv
set "PYTHON=%CD%\.venv\Scripts\python.exe"
"%PYTHON%" -m pip install -r requirements.txt
```

**The window does not load, or a browser window opens instead** — WebView2 may be missing. The app falls back to Edge/Chrome in app mode, then to the default browser.

**SmartScreen or antivirus blocks the `.exe`** — the file is not signed. Use *More info → Run anyway*, or ask IT to allow it.

**`PermissionError` when saving** — the lookup spreadsheet or the report is open in Excel. Close it and try again.
