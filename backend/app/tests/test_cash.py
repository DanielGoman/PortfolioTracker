import pytest
from decimal import Decimal


def test_deposit_ignores_shares_multiplier_for_ila_amount(client):
    """Price is total agorot; shares must not multiply ils_value for DEPOSIT."""
    response = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 100,
            "price": 288900,
            "currency": "ILA",
            "date": "2026-03-20",
        },
    )
    assert response.status_code == 200
    assert Decimal(str(response.json()["ils_value"])) == Decimal("2889")


def test_deposit_increases_balance(client):
    response = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1000,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )
    assert response.status_code == 200

    response = client.get("/api/portfolio/cash")
    assert response.status_code == 200
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("1000.0")


def test_withdraw_decreases_balance(client):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1000,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )
    response = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "WITHDRAW",
            "shares": 1,
            "price": 400,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )
    assert response.status_code == 200

    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("600.0")


def test_dividend_increases_balance(client):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "AAPL",
            "type": "DIVIDEND",
            "shares": 1,
            "price": 50,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )
    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("50.0")


def test_buy_decreases_balance(client):
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1000,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )

    client.post(
        "/api/transactions/",
        json={
            "ticker": "AAPL",
            "type": "BUY",
            "shares": 10,
            "price": 50,
            "currency": "ILS",
            "date": "2026-03-20",
        },
    )

    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("500.0")
