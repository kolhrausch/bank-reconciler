"""Legacy desktop flow (tkinter dialogs). The main entry point is app.py."""
import traceback
from tkinter import messagebox

import pandas as pd

try:
    from desktop_ui import pick_file, pick_bank_and_company
    from config import LOOKUP_PATH
    from processing import PROCESSORS

    lookup = pd.read_excel(LOOKUP_PATH)
    path = pick_file()
    if not path:
        raise SystemExit
    bank, company = pick_bank_and_company()
    print("File:", path, "| Bank:", bank, "| Company:", company)

    report = PROCESSORS[bank](path, company, bank, lookup)
    messagebox.showinfo("Done", f"Report saved to:\n{report}")

except SystemExit:
    pass  # cancelled by the user
except Exception:
    messagebox.showerror("Error", traceback.format_exc())
