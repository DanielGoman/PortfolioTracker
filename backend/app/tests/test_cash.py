import pytest
from decimal import Decimal

def test_deposit_increases_balance(client):
    # Deposit 1000 ILS
    response = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1000,
            "currency": "ILS",
            "date": "2026-03-20"
        }
    )
    assert response.status_code == 200
    
    # Check balance
    response = client.get("/api/portfolio/cash")
    assert response.status_code == 200
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("1000.0")

def test_withdraw_decreases_balance(client):
    # Deposit 1000 ILS
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 1000,
            "currency": "ILS",
            "date": "2026-03-20"
        }
    )
    # Withdraw 400 ILS
    response = client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "WITHDRAW",
            "shares": 1,
            "price": 400,
            "currency": "ILS",
            "date": "2026-03-20"
        }
    )
    assert response.status_code == 200
    
    # Check balance
    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("600.0")

def test_dividend_increases_balance(client):
    # Dividend 50 ILS
    client.post(
        "/api/transactions/",
        json={
            "ticker": "AAPL",
            "type": "DIVIDEND",
            "shares": 1,
            "price": 50,
            "currency": "ILS",
            "date": "2026-03-20"
        }
    )
    # Check balance
    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("50.0")

def test_buy_decreases_balance(client):
    # Deposit 1000 ILS
    client.post("/api/transactions/", json={"ticker": "CASH", "type": "DEPOSIT", "shares": 1, "price": 1000, "currency": "ILS", "date": "2026-03-20"})
    
    # Buy AAPL for 100 USD (FX rate 3.6 -> 360 ILS)
    
    # For now, let's just test with ILS buy.
    client.post(
        "/api/transactions/",
        json={
            "ticker": "AAPL",
            "type": "BUY",
            "shares": 10,
            "price": 50,
            "currency": "ILS",
            "date": "2026-03-20"
        }
    )
    
    # Check balance: 1000 - (10 * 50) = 500
    response = client.get("/api/portfolio/cash")
    assert Decimal(str(response.json()["balance_ils"])) == Decimal("500.0")
