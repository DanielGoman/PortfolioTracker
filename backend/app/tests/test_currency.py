import pytest
from decimal import Decimal
from pydantic import ValidationError

from app.currency import quote_native_to_ils_per_share
from app.schemas import TransactionCreate


def test_transaction_create_preserves_ila_agorot():
    tx = TransactionCreate(
        ticker="CASH",
        type="DEPOSIT",
        shares=1,
        price=100,
        currency="ila",
        date="2026-03-20",
    )
    assert tx.currency == "ILA"
    assert tx.price == Decimal("100")


def test_transaction_create_legacy_ils_major_becomes_ila_agorot():
    tx = TransactionCreate(
        ticker="CASH",
        type="DEPOSIT",
        shares=1,
        price=Decimal("10.5"),
        currency="ILS",
        date="2026-03-20",
    )
    assert tx.currency == "ILA"
    assert tx.price == Decimal("1050")


def test_transaction_create_rejects_eur():
    with pytest.raises(ValidationError):
        TransactionCreate(
            ticker="CASH",
            type="DEPOSIT",
            shares=1,
            price=100,
            currency="EUR",
            date="2026-03-20",
        )


def test_quote_native_to_ils_per_share_ila_agorot():
    # 100 agorot = ₪1; FX 1 → ₪1/share
    assert quote_native_to_ils_per_share("ILA", Decimal("100"), Decimal("1")) == Decimal("1")
    assert quote_native_to_ils_per_share("ila", Decimal("260000"), Decimal("1")) == Decimal("2600")


def test_quote_native_to_ils_per_share_usd_fx():
    assert quote_native_to_ils_per_share("USD", Decimal("10"), Decimal("3.5")) == Decimal("35")


def test_quote_native_to_ils_per_share_ils_major():
    assert quote_native_to_ils_per_share("ILS", Decimal("12.5"), Decimal("1")) == Decimal("12.5")


def test_api_accepts_ila_currency(client, test_db):
    r = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 5000,
            "currency": "ILA",
            "date": "2026-03-21",
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["currency"] == "ILA"
    assert Decimal(str(body["price"])) == Decimal("5000")
    assert Decimal(str(body["ils_value"])) == Decimal("50")
