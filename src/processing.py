"""Statement parsing and classification rules.

Each bank exports statements in its own layout. The column names in the
BANK LAYOUTS section are the (Portuguese) headers that each bank actually
prints, so they must stay as they are.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from config import (LOOKUP_PATH, LOOKUP_CATEGORY, LOOKUP_DESCRIPTION, CATEGORIES,
                    PIX_RULE_COMPANIES, GROUP_TAX_IDS, PARTNER_TAX_IDS,
                    PIX_DEFAULT_CATEGORY, GENERIC_DESCRIPTIONS, ONE_OFF_CATEGORIES)

try:
    from desktop_ui import ask_category      # tkinter dialog (legacy desktop flow)
except ImportError:                           # no tkinter: web / .exe build
    ask_category = None

# Columns of the generated report.
OUT_DATE = "Date"
OUT_DESCRIPTION = "Description"
OUT_TYPE = "Debit/Credit"
OUT_CATEGORY = "Category"
OUT_AMOUNT = "Amount"
OUT_COMPANY = "Company"
OUT_BANK = "Bank"
REPORT_COLUMNS = [OUT_DATE, OUT_DESCRIPTION, OUT_TYPE, OUT_CATEGORY,
                  OUT_AMOUNT, OUT_COMPANY, OUT_BANK]
CREDIT, DEBIT = "Credit", "Debit"


# ---------------------------------------------------------------- helpers

def read_statement(path, header, table_with=None):
    """Read a statement saved as .xlsx/.xls, HTML disguised as .xls, or CSV."""
    try:
        return pd.read_excel(path, header=header)
    except ValueError:
        with open(path, "rb") as f:
            start = f.read(300).lower()
        if b"<html" in start or b"<table" in start or b"<!doctype" in start:
            return pd.read_html(path, match=table_with, header=0,
                                thousands=None, encoding="utf-8")[0]
        return pd.read_csv(path, header=header, sep=None,
                           engine="python", encoding="latin-1")


def to_number(col):
    """Convert Brazilian-formatted text ('2.100,17', '-60,00', '-') to numbers."""
    if pd.api.types.is_numeric_dtype(col):
        return col.fillna(0)
    clean = (col.astype(str).str.strip()
             .str.replace(".", "", regex=False)
             .str.replace(",", ".", regex=False))
    return pd.to_numeric(clean, errors="coerce").fillna(0)


def apply_pix_rule(df, description_col):
    """Classify incoming PIX transfers by the payer's CPF/CNPJ."""
    tax_id = df[description_col].astype(str).str.extract(
        r"PIX RECEBIDO\s+(\d{14}|\d{11})\b", expand=False)

    for known_id, category in {**PARTNER_TAX_IDS, **GROUP_TAX_IDS}.items():
        df.loc[tax_id == known_id, LOOKUP_CATEGORY] = category

    known = list(PARTNER_TAX_IDS) + list(GROUP_TAX_IDS)
    df.loc[tax_id.notna() & ~tax_id.isin(known), LOOKUP_CATEGORY] = PIX_DEFAULT_CATEGORY
    return df


def classify(df, description_col, amount_col, date_col, company, bank,
             lookup, choose, output_dir):
    """Shared flow for every bank.

    1. Match each description against the lookup table.
    2. Apply the PIX rule (for the companies that use it).
    3. Ask `choose` for every description that is still unknown.
    4. Save the new descriptions to the lookup table.
    5. Write "Actuals <bank> <company>.xlsx" and return its path.

    `choose(description, amount, date, categories)` must return
    {"category": str | None, "cancelled": bool}.
    """
    df = df.reset_index(drop=True)
    df = df.merge(lookup, left_on=description_col,
                  right_on=LOOKUP_DESCRIPTION, how="left")

    if company in PIX_RULE_COMPANIES:
        df = apply_pix_rule(df, description_col)

    unknown = df[df[LOOKUP_CATEGORY].isna()]
    new_entries = {}      # description -> category (saved to the lookup)
    row_choices = {}      # row index -> category (one-off, not saved)

    print("Total rows:", len(df))
    print("Rows without category:", len(unknown))

    for index, row in unknown.iterrows():
        description = row[description_col]
        if description in new_entries:
            continue

        result = choose(description=description, amount=row[amount_col],
                        date=row[date_col], categories=CATEGORIES)
        category = result["category"]
        if result["cancelled"] or category is None:
            raise SystemExit("Cancelled")

        one_off = (any(t in str(description) for t in GENERIC_DESCRIPTIONS)
                   or category in ONE_OFF_CATEGORIES)
        if one_off:
            row_choices[index] = category
        else:
            new_entries[description] = category
        print("Category chosen:", category)

    if new_entries:
        added = pd.DataFrame({LOOKUP_CATEGORY: list(new_entries.values()),
                              LOOKUP_DESCRIPTION: list(new_entries.keys())})
        lookup = (pd.concat([lookup, added])
                  .drop_duplicates(LOOKUP_DESCRIPTION))
        lookup.to_excel(LOOKUP_PATH, index=False)

    missing = df[LOOKUP_CATEGORY].isna()
    df.loc[missing, LOOKUP_CATEGORY] = df.loc[missing, description_col].map(new_entries)
    for index, category in row_choices.items():
        df.loc[index, LOOKUP_CATEGORY] = category

    report = pd.DataFrame({
        OUT_DATE: df[date_col],
        OUT_DESCRIPTION: df[description_col],
        OUT_TYPE: np.where(df[amount_col] > 0, CREDIT, DEBIT),
        OUT_CATEGORY: df[LOOKUP_CATEGORY],
        OUT_AMOUNT: df[amount_col],
        OUT_COMPANY: company,
        OUT_BANK: bank,
    })

    path = Path(output_dir) / f"Actuals {bank} {company}.xlsx"
    report.to_excel(path, index=False)
    return path


# ------------------------------------------------------------ bank layouts
# Optional parameters (same for all three functions):
#   choose      -> decides the category of a new description.
#                  Default: the tkinter dialog. The web server passes its own.
#   output_dir  -> where the report is written. Default: current folder.

def process_santander(path, company, bank, lookup,
                      choose=ask_category, output_dir="."):
    df = pd.read_excel(path, header=2)
    return classify(df, "Histórico", "Valor (R$)", "Data",
                    company, bank, lookup, choose, output_dir)


def process_itau(path, company, bank, lookup,
                 choose=ask_category, output_dir="."):
    df = pd.read_excel(path, header=9)

    # drop balance rows
    df = df[~df["Lançamento"].astype(str).str.strip().str.upper().str.startswith("SALDO")]
    # the payee name ("Razão Social") is more specific than the entry text
    df["Razão Social"] = df["Razão Social"].fillna(df["Lançamento"])

    return classify(df, "Razão Social", "Valor (R$)", "Data",
                    company, bank, lookup, choose, output_dir)


def process_daycoval(path, company, bank, lookup,
                     choose=ask_category, output_dir="."):
    df = read_statement(path, header=6, table_with="Lancamento")
    df.columns = df.columns.str.strip()

    # drop empty and balance rows
    df = df.dropna(subset=["Lancamento"])
    df = df[~df["Lancamento"].astype(str).str.strip().str.lower().str.startswith("saldo")]

    # normalise whitespace and line breaks in the description
    df["Lancamento"] = (df["Lancamento"].astype(str)
                        .str.replace(r"\s+", " ", regex=True).str.strip())

    # merge debit and credit into a single signed amount ("-" and blanks -> 0)
    for col in ["Debito (R$)", "Credito (R$)"]:
        df[col] = to_number(df[col])
    df["Valor (R$)"] = df["Credito (R$)"] + df["Debito (R$)"]

    return classify(df, "Lancamento", "Valor (R$)", "Data",
                    company, bank, lookup, choose, output_dir)


PROCESSORS = {
    "Santander": process_santander,
    "Itaú": process_itau,
    "Daycoval": process_daycoval,
}
