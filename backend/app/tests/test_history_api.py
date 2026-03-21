import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from datetime import date, timedelta
from app import models

def test_read_portfolio_history(client: TestClient, test_db):
    # 1. Setup mock history data
    today = date.today()
    history_points = [
        models.PortfolioHistory(
            date=today - timedelta(days=i),
            total_value_ils=10000 + i * 100,
            total_pnl_ils=0,
        )
        for i in range(40)
    ]
    test_db.add_all(history_points)
    test_db.commit()

    # 2. Test default (1M)
    response = client.get("/api/portfolio/history")
    assert response.status_code == 200
    data = response.json()
    assert "points" in data
    assert data.get("pct_baseline_date") is None
    # 1M is 30 days, so should return 31 points (including today)
    assert len(data["points"]) == 31

    # 3. Test 3M (should return all 40 points)
    response = client.get("/api/portfolio/history?range=3M")
    assert response.status_code == 200
    assert len(response.json()["points"]) == 40

    # 4. Test ALL
    response = client.get("/api/portfolio/history?range=ALL")
    assert response.status_code == 200
    assert len(response.json()["points"]) == 40


def test_read_portfolio_history_rebuild_triggers_recalculate(client: TestClient, test_db):
    with patch(
        "app.api.endpoints.portfolio.HistoryService.recalculate_history",
        return_value=3,
    ) as mock_recalc:
        r = client.get("/api/portfolio/history?range=1M&rebuild=true")
    assert r.status_code == 200
    mock_recalc.assert_called_once()
