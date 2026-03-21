"""TRNS-06, TRNS-07, HOLD-06 — commission, tax, cash flows, invested capital."""

from decimal import Decimal
from unittest.mock import patch

from app.services.txn_ils import compute_ils_value
from app import schemas


def test_buy_persists_commission_and_ils_includes_commission(client, test_db):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 10_000_000,
            "currency": "ILA",
            "date": "2024-01-01",
        },
    )
    with patch(
        "app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.6")
    ):
        client.post(
            "/api/transactions/",
            json={
                "ticker": "CMRX",
                "type": "BUY",
                "shares": 10,
                "price": "100",
                "currency": "USD",
                "commission": "5",
                "date": "2024-01-02",
            },
        )

    r = client.get("/api/transactions/?limit=20")
    assert r.status_code == 200
    rows = r.json()
    buy = next(x for x in rows if x["type"] == "BUY" and x["ticker"] == "CMRX")
    assert buy["commission"] is not None
    assert Decimal(str(buy["commission"])) == Decimal("5")
    # base 10*100*3.6 + comm 5*3.6
    assert Decimal(str(buy["ils_value"])) == Decimal("3618")

    tc = schemas.TransactionCreate(
        ticker="CMRX",
        type="BUY",
        shares=Decimal("10"),
        price=Decimal("100"),
        currency="USD",
        commission=Decimal("5"),
        date=buy["date"],
        fx_rate=Decimal("3.6"),
    )
    assert compute_ils_value(tc, Decimal("3.6")) == Decimal("3618")


def test_sell_ils_reduced_when_tax_set(client, test_db):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 10_000_000,
            "currency": "ILA",
            "date": "2024-01-01",
        },
    )
    with patch(
        "app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.6")
    ):
        client.post(
            "/api/transactions/",
            json={
                "ticker": "TAXR",
                "type": "BUY",
                "shares": 10,
                "price": "50",
                "currency": "USD",
                "date": "2024-01-02",
            },
        )
        client.post(
            "/api/transactions/",
            json={
                "ticker": "TAXR",
                "type": "SELL",
                "shares": 10,
                "price": "200",
                "currency": "USD",
                "tax": "10",
                "date": "2024-01-03",
            },
        )

    r = client.get("/api/transactions/?limit=20")
    sell = next(x for x in r.json() if x["type"] == "SELL" and x["ticker"] == "TAXR")
    # 200*10*3.6 - 10*3.6 = 7200 - 36
    assert Decimal(str(sell["ils_value"])) == Decimal("7164")


def test_withdraw_lowers_invested_capital_ils(client, test_db):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1_000_000,
            "currency": "ILA",
            "date": "2024-01-01",
        },
    )
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "WITHDRAW",
            "shares": 1,
            "price": 300_000,
            "currency": "ILA",
            "date": "2024-01-02",
        },
    )

    with patch(
        "app.api.endpoints.portfolio.MarketService.update_prices_cache",
        return_value=None,
    ), patch("app.api.endpoints.portfolio.HistoryService.recalculate_history"):
        r = client.get("/api/portfolio/?refresh=false")
    assert r.status_code == 200
    summary = r.json()["summary"]
    assert Decimal(str(summary["invested_capital_ils"])) == Decimal("7000")
    assert "invested_capital_ils" in summary
