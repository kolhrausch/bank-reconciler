"""Settings: banks, companies, categories and classification rules.

Every company name, tax ID and account number in this file is FICTITIOUS.
Replace them with your own values before using the tool on real statements.
"""
import os
from pathlib import Path

# Category lookup spreadsheet (two columns: "Category" and "Statement Description").
# For team use, point it to a shared network folder, e.g.:
#   LOOKUP_PATH=\\fileserver\finance\category_lookup.xlsx
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOOKUP_PATH = Path(os.environ.get("LOOKUP_PATH",
                                  _PROJECT_ROOT / "samples" / "category_lookup.xlsx"))

# Column names of the lookup spreadsheet.
LOOKUP_CATEGORY = "Category"
LOOKUP_DESCRIPTION = "Statement Description"

COMPANIES = [
    "Bluebay Foods",
    "Cedar Trading",
    "Harbor Goods",
    "Maple Retail",
    "Orchid Cosmetics",
    "Pinecrest Logistics",
    "Summit Services",
    "Willow Franchising",
]

# Banks whose statement layout is supported (see processing.py).
BANKS = [
    "Santander",
    "Itaú",
    "Daycoval",
]

CATEGORIES = [
    "Accounting Fees",
    "Administrative Expenses",
    "Bank Fees",
    "Blocked Funds",
    "Certificates",
    "Cleaning and Hygiene Supplies",
    "Commissions",
    "Condominium Fees",
    "Contractor (PJ)",
    "Customer Receipts",
    "Debt Rollover",
    "CPA",
    "Electricity",
    "Export",
    "FGTS",
    "Franchise Fee Receipts",
    "Franchise Receipts",
    "Freight",
    "Fuel",
    "Furniture and Fixtures",
    "Gas",
    "Health Insurance",
    "ICMS",
    "Insurance",
    "Interest",
    "Intercompany Loan",
    "Investment",
    "IOF",
    "IPTU",
    "Labor Claims",
    "Legal",
    "Legal Fees",
    "Legal Settlement",
    "Licenses and Permits",
    "Machinery and Equipment",
    "Maintenance",
    "Marketing",
    "Meal Vouchers",
    "Miscellaneous Expenses",
    "Miscellaneous Materials",
    "Notary Expenses",
    "Occupational Health and Safety",
    "Office Supplies",
    "Owner Draw - Partner A",
    "Owner Draw - Partner B",
    "Owner Draw - Partner C",
    "Owner Draw - Partner D",
    "Payroll Loan",
    "Printed Materials",
    "Quality",
    "Raw Materials",
    "Rebate Receipts",
    "Refund",
    "Rent",
    "Retail Receipts",
    "Salary",
    "Salary Advance",
    "Settlement",
    "Severance",
    "Software and Systems",
    "Staff Cafeteria",
    "Subscriptions",
    "Taxes",
    "Taxes and Fees",
    "Telephone Expenses",
    "Temporary Staff / Freelancer",
    "Third-Party Services",
    "Thirteenth Salary",
    "Transport Vouchers",
    "Travel Expenses",
    "Uniforms",
    "Union Dues",
    "Vacation Pay",
    "Vehicle Expenses",
    "Water",
    "Audits",
    "Equipment Rental",
]
CATEGORIES.sort()

# ---------------------------------------------------------------- PIX rule
# Incoming PIX transfers carry the payer's tax ID (CPF = 11 digits,
# CNPJ = 14 digits) in the description, e.g. "PIX RECEBIDO 11111111000100".
# Transfers from group companies or partners get a fixed category; any other
# incoming PIX is treated as a customer receipt.
# All IDs below are fictitious (repeated digits are never valid tax IDs).
PIX_RULE_COMPANIES = ("Harbor Goods", "Bluebay Foods")

GROUP_TAX_IDS = {
    "11111111000100": "Intercompany Loan",
    "11111111000200": "Intercompany Loan",
    "22222222000100": "Intercompany Loan",
    "33333333000100": "Intercompany Loan",
    "44444444000100": "Intercompany Loan",
    "55555555000100": "Intercompany Loan",
    "66666666000100": "Debt Rollover",
    "77777777000100": "Debt Rollover",
}

PARTNER_TAX_IDS = {
    "00000000000": "Owner Draw - Partner A",
}

PIX_DEFAULT_CATEGORY = "Customer Receipts"

# --------------------------------------------------------- one-off choices
# Generic descriptions (batch payments, payroll, etc.) that mean different
# things each time. A category chosen for them applies to that row only and
# is NOT saved to the lookup table. These are the texts the banks print;
# the account numbers are fictitious.
GENERIC_DESCRIPTIONS = [
    "Pagfor Pix Mesma Inst-diferent",
    "Debito Pagamento De Salario PAGSAL:",
    "DEBITO PAGAMENTO DE SALARIO  PAGSAL:",
    "SISPAG FORNECEDORES",
    "PAGAMENTO DE TITULO  0001.0000000001",
    "PAGAMENTO DE TITULO  0001.0000000002",
    "PAGFOR PIX MESMA INST-DIFERENT TIT  0001.0000000001",
    "PAGFOR PIX OUTRA INST- DIFEREN TIT  0001.0000000001",
    "PAGFOR PIX MESMA INST-DIFERENT TIT  0001.0000000002",
    "PAGFOR PIX OUTRA INST- DIFEREN TIT  0001.0000000002",
    "PGTO FORNEC TIT PROPRIOS  0001.0000000001",
]

# Categories that vary per person/payment (payroll items, travel, ...).
# Choosing one of these also applies to the current row only.
ONE_OFF_CATEGORIES = [
    "Vacation Pay",
    "Severance",
    "Salary",
    "Salary Advance",
    "Temporary Staff / Freelancer",
    "Contractor (PJ)",
    "Thirteenth Salary",
    "Travel Expenses",
    "Payroll Loan",
    "Franchise Fee Receipts",
]
