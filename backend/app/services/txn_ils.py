"""Compute ILS ledger value for a transaction from price, FX, commission, and tax."""

from decimal import Decimal

from .. import schemas


def compute_ils_value(transaction: schemas.TransactionCreate, fx_rate: Decimal) -> Decimal:
    t = (transaction.type or "").upper()
    calc_shares = transaction.shares
    if t in ("DEPOSIT", "WITHDRAW"):
        calc_shares = Decimal("1.0")
    elif t in ("DIVIDEND", "INTEREST") and calc_shares == 0:
        calc_shares = Decimal("1.0")

    comm = transaction.commission or Decimal("0")
    tax = transaction.tax or Decimal("0")

    if transaction.currency == "ILA":
        base = (transaction.price / Decimal(100)) * calc_shares * fx_rate
        comm_ils = (comm / Decimal(100)) * fx_rate if comm else Decimal("0")
        tax_ils = (tax / Decimal(100)) * fx_rate if tax else Decimal("0")
    else:
        base = transaction.price * calc_shares * fx_rate
        comm_ils = comm * fx_rate if comm else Decimal("0")
        tax_ils = tax * fx_rate if tax else Decimal("0")

    if t == "BUY":
        return base + comm_ils
    if t == "SELL":
        return base - comm_ils - tax_ils
    if t == "DEPOSIT":
        return base - comm_ils
    if t == "WITHDRAW":
        return base + comm_ils
    return base
