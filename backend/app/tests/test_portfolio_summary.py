import pytest
from unittest.mock import patch
from decimal import Decimal
from app import models

def test_portfolio_summary_calculations(client, test_db):
    # 1. Setup initial cash: 20000 ILS (= 2_000_000 agorot)
    client.post("/api/transactions/", json={
        "ticker": "CASH", "type": "DEPOSIT", "shares": 1, "price": 2_000_000, "currency": "ILA", "date": "2026-03-20"
    })
    
    # 2. Buy 10 AAPL at $150 (FX 3.5) = 10 * 150 * 3.5 = 5250 ILS
    # We patch the FX rate here
    with patch("app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.5")):
        client.post("/api/transactions/", json={
            "ticker": "AAPL", "type": "BUY", "shares": 10, "price": 150, "currency": "USD", "date": "2026-03-21"
        })
    
    # 3. Buy 10 more AAPL at $160 (FX 3.6) = 10 * 160 * 3.6 = 5760 ILS
    # Total cost = 5250 + 5760 = 11010 ILS
    # Total shares = 20
    # Avg cost = 11010 / 20 = 550.5 ILS
    with patch("app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.6")):
        client.post("/api/transactions/", json={
            "ticker": "AAPL", "type": "BUY", "shares": 10, "price": 160, "currency": "USD", "date": "2026-03-22"
        })

    # 4. Sell 5 AAPL at $170 (FX 3.7) = 5 * 170 * 3.7 = 3145 ILS
    # Proceeds = 3145 ILS
    # Cost of 5 shares = 5 * 550.5 = 2752.5 ILS
    # Realized P&L = 3145 - 2752.5 = 392.5 ILS
    with patch("app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.7")):
        client.post("/api/transactions/", json={
            "ticker": "AAPL", "type": "SELL", "shares": 5, "price": 170, "currency": "USD", "date": "2026-03-23"
        })
    
    # Remaining shares = 15
    # Avg cost = 550.5 ILS
    
    # Current Value ILS = 15 * 180 * 3.8 = 10260 ILS
    # Unrealized P&L = (15 * 180 * 3.8) - (15 * 550.5) = 10260 - 8257.5 = 2002.5 ILS
    
    # Yesterday Value ILS = 15 * 175 * 3.75 = 9843.75 ILS
    # Day Change ILS = 10260 - 9843.75 = 416.25 ILS

    # Mock Market Prices
    def mock_update(db, tickers, force=False):
        # We add the prices directly to the DB
        # AAPL: price $180, yesterday $175
        aapl = models.MarketPrice(
            ticker="AAPL",
            price=Decimal("180"),
            yesterday_close=Decimal("175"),
            quote_currency="USD",
        )
        # USDILS: rate 3.8, yesterday 3.75
        usdils = models.MarketPrice(ticker="USDILS=X", price=Decimal("3.8"), yesterday_close=Decimal("3.75"))
        db.add(aapl)
        db.add(usdils)
        db.commit()
        return True

    with patch(
        "app.api.endpoints.portfolio.MarketService.update_prices_cache",
        side_effect=mock_update,
    ), patch("app.api.endpoints.portfolio.HistoryService.recalculate_history"):
        response = client.get("/api/portfolio/?refresh=True")
        assert response.status_code == 200
        data = response.json()
        
        summary = data["summary"]
        assert Decimal(str(summary["invested_capital_ils"])) == Decimal("20000.0")
        assert Decimal(str(summary["total_deposits_ils"])) == Decimal("20000.0")
        assert Decimal(str(summary["total_withdrawals_ils"])) == Decimal("0")
        assert Decimal(str(summary["realized_pnl_ils"])) == Decimal("392.5")
        assert Decimal(str(summary["unrealized_pnl_ils"])) == Decimal("2002.5")
        # Stock 10260 ILS + cash 12135 (20k - buys + sell proceeds)
        assert Decimal(str(summary["total_value_ils"])) == Decimal("22395.0")
        assert Decimal(str(summary["day_change_ils"])) == Decimal("416.25")
        
        # Total P&L = 2002.5 + 392.5 = 2395.0
        assert Decimal(str(summary["total_pnl_ils"])) == Decimal("2395.0")
        
        # Day change % uses total portfolio (cash + positions) as denominator
        expected_pct = (Decimal("416.25") / (Decimal("22395.0") - Decimal("416.25"))) * 100
        assert round(Decimal(str(summary["day_change_pct"])), 4) == round(expected_pct, 4)
        
        # Position check
        assert len(data["positions"]) == 1
        pos = data["positions"][0]
        assert pos["ticker"] == "AAPL"
        assert Decimal(str(pos["shares"])) == Decimal("15")
        assert Decimal(str(pos["average_cost"])) == Decimal("550.5")
        assert Decimal(str(pos["current_price"])) == Decimal("684.0") # 180 * 3.8
        assert Decimal(str(pos["market_value"])) == Decimal("10260.0")
        assert Decimal(str(pos["unrealized_pnl"])) == Decimal("2002.5")
        assert Decimal(str(pos["day_change"])) == Decimal("416.25")


def test_portfolio_ila_ta_quote_agorot_converted_to_shekels(client, test_db):
    """Yahoo/cache .TA prices are agorot; portfolio must not treat them as shekels (100× bug)."""
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 500_000,
            "currency": "ILA",
            "date": "2026-03-20",
        },
    )
    client.post(
        "/api/transactions/",
        json={
            "ticker": "ESLT.TA",
            "type": "BUY",
            "shares": 1,
            "price": 250_000,
            "currency": "ILA",
            "date": "2026-03-21",
        },
    )

    def mock_update(db, tickers, force=False):
        db.add(
            models.MarketPrice(
                ticker="ESLT.TA",
                price=Decimal("260000"),
                yesterday_close=Decimal("255000"),
                quote_currency="ILA",
            )
        )
        db.commit()
        return True

    with patch(
        "app.api.endpoints.portfolio.MarketService.update_prices_cache",
        side_effect=mock_update,
    ), patch("app.api.endpoints.portfolio.HistoryService.recalculate_history"):
        response = client.get("/api/portfolio/?refresh=True")
    assert response.status_code == 200
    data = response.json()
    pos = next(p for p in data["positions"] if p["ticker"] == "ESLT.TA")
    assert Decimal(str(pos["current_price"])) == Decimal("2600")
    assert Decimal(str(pos["market_value"])) == Decimal("2600")


def test_portfolio_quote_uses_yahoo_currency_when_ledger_ila_wrong(client, test_db):
    """USD live quote must not be divided by 100 when ledger currency was mis-set to ILA."""
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 5_000_000,
            "currency": "ILA",
            "date": "2026-03-20",
        },
    )
    with patch("app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.5")):
        client.post(
            "/api/transactions/",
            json={
                "ticker": "NVDA",
                "type": "BUY",
                "shares": 1,
                "price": 100,
                "currency": "USD",
                "date": "2026-03-21",
            },
        )

    row = test_db.query(models.Transaction).filter(models.Transaction.ticker == "NVDA").one()
    row.currency = "ILA"
    test_db.commit()

    def mock_update(db, tickers, force=False):
        db.add(
            models.MarketPrice(
                ticker="NVDA",
                price=Decimal("172.93"),
                yesterday_close=Decimal("170"),
                quote_currency="USD",
            )
        )
        db.add(
            models.MarketPrice(
                ticker="USDILS=X",
                price=Decimal("3.11"),
                yesterday_close=Decimal("3.10"),
            )
        )
        db.commit()
        return True

    with patch(
        "app.api.endpoints.portfolio.MarketService.update_prices_cache",
        side_effect=mock_update,
    ), patch("app.api.endpoints.portfolio.HistoryService.recalculate_history"):
        response = client.get("/api/portfolio/?refresh=True")
    assert response.status_code == 200
    pos = next(p for p in response.json()["positions"] if p["ticker"] == "NVDA")
    expected = Decimal("172.93") * Decimal("3.11")
    assert Decimal(str(pos["current_price"])) == expected
