@echo off
rem Builds dist\BankReconciler.exe (single file, no console window).
rem Layout: build_exe.bat, requirements.txt and web\ live here; the .py files are in src\
cd /d "%~dp0"

python -m pip --version >nul 2>&1
if not errorlevel 1 (
  python -m pip install -r requirements.txt || goto error
)

python -m PyInstaller --noconfirm --clean --onefile --noconsole ^
  --name BankReconciler ^
  --paths src ^
  --add-data "web;web" ^
  --hidden-import openpyxl ^
  --collect-all webview ^
  --exclude-module tkinter ^
  src\app.py || goto error

echo.
echo Done: dist\BankReconciler.exe
pause
exit /b 0

:error
echo.
echo Something went wrong. See the message above.
pause
exit /b 1
