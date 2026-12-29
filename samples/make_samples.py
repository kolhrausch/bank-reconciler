"""Generate the fictitious sample files used to try the tool.

    python samples/make_samples.py

Creates, next to this script:
  category_lookup.xlsx    - lookup table (Category / Statement Description)
  santander_sample.xlsx   - statement in the Santander layout
  itau_sample.xlsx        - statement in the Itaú layout
  daycoval_sample.xlsx    - statement in the Daycoval layout

All names, tax IDs and amounts are invented.
"""
from pathlib import Path

from openpyxl import Workbook

HERE = Path(__file__).resolve().parent


def save(rows, preamble, name):
    """Write `preamble` lines, then the table, so the header lands on the
    row the bank's real export uses."""
    wb = Workbook()
    ws = wb.active
    for line in preamble:
        ws.append([line])
    for row in rows:
        ws.append(row)
    wb.save(HERE / name)


def lookup():
    rows = [
        ("Category", "Statement Description"),
        ("Bank Fees", "TARIFA BANCARIA CESTA"),
        ("Bank Fees", "TARIFA PIX ENVIADO"),
        ("Electricity", "PAGAMENTO CONTA LUZ - ACME ENERGIA"),
        ("Water", "PAGAMENTO CONTA AGUA - CIA AGUAS EXEMPLO"),
        ("Raw Materials", "Fictional Grain Supplier Ltda"),
        ("Raw Materials", "Sample Packaging Co"),
        ("Rent", "ALUGUEL - IMOBILIARIA MODELO"),
        ("Software and Systems", "Demo Software SA"),
        ("Taxes", "DARF RECEITA FEDERAL"),
        ("Customer Receipts", "RECEBIMENTO BOLETO COBRANCA"),
    ]
    wb = Workbook()
    ws = wb.active
    for r in rows:
        ws.append(r)
    wb.save(HERE / "category_lookup.xlsx")


def santander():
    rows = [
        ("Data", "Histórico", "Documento", "Valor (R$)", "Saldo (R$)"),
        ("02/01/2026", "TARIFA BANCARIA CESTA", "000001", -89.90, 10010.10),
        ("03/01/2026", "PIX RECEBIDO 11111111000100", "000002", 15000.00, 25010.10),
        ("05/01/2026", "PIX RECEBIDO 12345678901", "000003", 1250.00, 26260.10),
        ("06/01/2026", "PAGAMENTO CONTA LUZ - ACME ENERGIA", "000004", -1834.55, 24425.55),
        ("08/01/2026", "DARF RECEITA FEDERAL", "000005", -4210.00, 20215.55),
        ("10/01/2026", "PAGFOR PIX MESMA INST-DIFERENT TIT  0001.0000000001", "000006", -3200.00, 17015.55),
        ("12/01/2026", "COMPRA CARTAO - POSTO EXEMPLO", "000007", -310.40, 16705.15),
        ("15/01/2026", "COMPRA CARTAO - POSTO EXEMPLO", "000008", -295.10, 16410.05),
        ("20/01/2026", "PIX RECEBIDO 66666666000100", "000009", 50000.00, 66410.05),
        ("25/01/2026", "PIX RECEBIDO 00000000000", "000010", 3000.00, 69410.05),
    ]
    save(rows, ["Extrato de Conta Corrente - EXEMPLO", "Agência 0001 Conta 00000-0"],
         "santander_sample.xlsx")


def itau():
    rows = [
        ("Data", "Lançamento", "Razão Social", "CPF/CNPJ", "Valor (R$)", "Saldo (R$)"),
        ("01/02/2026", "SALDO ANTERIOR", None, None, None, 8000.00),
        ("02/02/2026", "SISPAG FORNECEDORES", "Fictional Grain Supplier Ltda", "88888888000100", -12500.00, -4500.00),
        ("03/02/2026", "SISPAG FORNECEDORES", "Sample Packaging Co", "99999999000100", -2340.75, -6840.75),
        ("04/02/2026", "PIX RECEBIDO", "Example Customer Ltda", "12121212000100", 21000.00, 14159.25),
        ("05/02/2026", "TARIFA PIX ENVIADO", None, None, -2.50, 14156.75),
        ("09/02/2026", "SISPAG FORNECEDORES", "Demo Software SA", "13131313000100", -799.00, 13357.75),
        ("11/02/2026", "SISPAG FORNECEDORES", "Freight Example Transportes", "14141414000100", -1480.00, 11877.75),
        ("28/02/2026", "SALDO DO DIA", None, None, None, 11877.75),
    ]
    preamble = ["Extrato Mensal - EXEMPLO", "", "Agência: 0001", "Conta: 00000-0",
                "Período: 01/02/2026 a 28/02/2026", "", "", "", ""]
    save(rows, preamble, "itau_sample.xlsx")


def daycoval():
    rows = [
        ("Data", "Lancamento", "Debito (R$)", "Credito (R$)", "Saldo (R$)"),
        ("02/03/2026", "Saldo anterior", "-", "-", "5.000,00"),
        ("03/03/2026", "TED RECEBIDA  EXAMPLE\nCUSTOMER LTDA", "-", "7.800,00", "12.800,00"),
        ("04/03/2026", "ALUGUEL - IMOBILIARIA MODELO", "-4.500,00", "-", "8.300,00"),
        ("05/03/2026", "IOF  SOBRE OPERACAO", "-12,37", "-", "8.287,63"),
        ("10/03/2026", "Debito Pagamento De Salario PAGSAL:  12 PAGTOS", "-6.900,00", "-", "1.387,63"),
    ]
    preamble = ["Banco - Extrato", "Cliente: EXEMPLO", "Conta: 00000-0",
                "Período: 01/03/2026 a 31/03/2026", "", ""]
    save(rows, preamble, "daycoval_sample.xlsx")


if __name__ == "__main__":
    lookup()
    santander()
    itau()
    daycoval()
    print("Sample files written to", HERE)
