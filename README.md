# Bank Reconciler — Financial Actuals Automation

A Python tool that turns raw bank statements into a categorized **financial actuals** report (cash-basis inflows and outflows by category, company and bank).

> All company names, tax IDs, account numbers and amounts in this repository are **fictitious**. No real statements, lookup tables or reports are included.

## The problem

Preparing the actuals means going through the statements of several group companies, each with accounts at different banks. Every inflow and outflow has to be classified by category: intercompany loans, raw materials, suppliers, taxes, payroll, transfers and so on. Done by hand, this is slow and error-prone.

## The solution

The tool imports a statement and classifies each transaction using a lookup table of known descriptions. When it finds a description it has never seen, it asks the user for the category once, and that answer is remembered for every future run (and for every colleague sharing the same lookup file).

- An incoming PIX transfer from a group company is classified as **Intercompany Loan** (matched by CNPJ); one from a partner (matched by CPF) as an **Owner Draw** for that partner.
- A payment to a known supplier is classified as **Raw Materials**.
- Generic descriptions (batch supplier payments, payroll) are asked row by row and never memorized, because they mean something different each time.

The output is a standardized Excel report: date, description, debit/credit, category, amount, company and bank.

![flow](https://img.shields.io/badge/statement-%E2%86%92%20lookup%20%E2%86%92%20rules%20%E2%86%92%20ask%20%E2%86%92%20report-0e6b58)

## How it works

1. The user uploads a statement and picks the bank and the company.
2. Each description is matched against the lookup table.
3. Rules handle known cases (e.g. incoming PIX classified by the payer's CPF/CNPJ).
4. Every unknown description is shown in the UI, one at a time, for the user to classify.
5. New classifications are saved to the lookup table.
6. `Actuals <bank> <company>.xlsx` is written and summarized on screen (totals, net by category, searchable table).

## Supported statement layouts

| Bank      | Format                                 |
|-----------|----------------------------------------|
| Santander | .xlsx, header on row 3                 |
| Itaú      | .xlsx, header on row 10, payee column  |
| Daycoval  | .xlsx, .xls (HTML), or .csv; separate debit/credit columns in Brazilian number format |

The parsers read the column headers exactly as each bank exports them (in Portuguese), so those names are kept in `src/processing.py`.

## Tech stack

Python · pandas · NumPy · Flask (local API) · HTML/CSS/JS (UI) · pywebview (desktop window) · openpyxl / lxml (statement parsing) · PyInstaller (Windows executable)

## Project structure

```
├── src/
│   ├── app.py            # entry point: starts the local server and opens the window
│   ├── server.py         # Flask API used by the UI
│   ├── processing.py     # statement parsers and classification rules
│   ├── config.py         # companies, banks, categories, PIX and one-off rules
│   ├── main.py           # legacy desktop flow (tkinter dialogs)
│   └── desktop_ui.py     # tkinter dialogs used by main.py
├── web/index.html        # single-page UI
├── samples/              # fictitious statements + lookup table (and the script that makes them)
├── docs/BUILD.md         # how to build the Windows .exe
└── build_exe.bat         # one-click build
```

## Getting started

```
pip install -r requirements.txt
python src/app.py          # desktop window
# or
python src/server.py       # opens http://127.0.0.1:5000 in the browser
```

Then upload one of the files in `samples/` and pick the matching bank. Use **Harbor Goods** or **Bluebay Foods** as the company to see the PIX rule in action.

By default the lookup table is `samples/category_lookup.xlsx`. Point the tool to your own file by setting the `LOOKUP_PATH` environment variable (or editing `src/config.py`); for team use, put it in a shared network folder. Reports are written to `output/` (or `Documents\Actuals` when running the .exe).

To regenerate the sample files: `python samples/make_samples.py`.

## Building the executable

See [docs/BUILD.md](docs/BUILD.md), or run `build_exe.bat` on Windows.
