"""Legacy desktop dialogs (tkinter), used by main.py."""
import tkinter as tk
from tkinter import ttk, filedialog

from config import BANKS, COMPANIES


def pick_file():
    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(
        title="Select a bank statement",
        filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
    )
    root.destroy()
    return path


def pick_bank_and_company():
    window = tk.Tk()
    window.title("Select bank and company")
    window.geometry("450x350")

    tk.Label(window, text="Bank", font=("Arial", 16)).pack(pady=10)
    bank_box = ttk.Combobox(window, values=BANKS, state="readonly", font=("Arial", 14))
    bank_box.pack(pady=10)
    bank_box.current(0)

    tk.Label(window, text="Company", font=("Arial", 16)).pack(pady=10)
    company_box = ttk.Combobox(window, values=COMPANIES, state="readonly", font=("Arial", 14))
    company_box.pack(pady=10)
    company_box.current(0)

    selection = {"bank": None, "company": None}

    def confirm():
        selection["bank"] = bank_box.get()
        selection["company"] = company_box.get()
        window.destroy()

    tk.Button(window, text="Confirm", command=confirm, font=("Arial", 14)).pack(pady=10)
    window.mainloop()
    return selection["bank"], selection["company"]


def ask_category(description, amount, date, categories):
    window = tk.Tk()
    window.title("New description")
    window.geometry("600x300")

    tk.Label(window, text="New description found:", font=("Arial", 12)).pack(pady=10)
    for text in (description, amount, date):
        tk.Label(window, text=text, font=("Arial", 12)).pack(pady=5)

    box = ttk.Combobox(window, values=categories, state="readonly")
    box.pack(pady=15)
    box.current(0)

    result = {"category": None, "cancelled": False}

    def confirm():
        result["category"] = box.get()
        window.destroy()

    def cancel():
        result["cancelled"] = True
        window.destroy()

    tk.Button(window, text="Confirm", command=confirm).pack()
    tk.Button(window, text="Cancel", command=cancel).pack()
    window.mainloop()
    return result
