"""SET-01, LIST-01, LIST-02 — settings and curated lists API."""

from unittest.mock import patch

from app import models


def test_settings_get_default(client, test_db):
    r = client.get("/api/settings/")
    assert r.status_code == 200
    data = r.json()
    assert "default_sell_tax_rate" in data
    assert float(data["default_sell_tax_rate"]) == 0.0


def test_settings_post_and_persist(client, test_db):
    r = client.post("/api/settings/", json={"default_sell_tax_rate": 0.15})
    assert r.status_code == 200
    assert float(r.json()["default_sell_tax_rate"]) == 0.15
    r2 = client.get("/api/settings/")
    assert float(r2.json()["default_sell_tax_rate"]) == 0.15


def test_settings_post_invalid_rate_returns_422(client, test_db):
    r = client.post("/api/settings/", json={"default_sell_tax_rate": 1.5})
    assert r.status_code == 422


def test_favorites_add_get_delete(client, test_db):
    with patch("app.api.endpoints.lists.get_asset_name", return_value="ABC Corp"):
        client.post("/api/lists/favorites/ABC")
        r = client.get("/api/lists/favorites")
    assert r.status_code == 200
    items = r.json()["items"]
    assert any(x["ticker"] == "ABC" for x in items)

    client.delete("/api/lists/favorites/ABC")
    r2 = client.get("/api/lists/favorites")
    assert r2.json()["items"] == []


def test_watchlist_add_get_delete(client, test_db):
    with patch("app.api.endpoints.lists.get_asset_name", return_value="XYZ Inc"):
        client.post("/api/lists/watchlist/XYZ")
        r = client.get("/api/lists/watchlist")
    assert r.status_code == 200
    items = r.json()["items"]
    assert any(x["ticker"] == "XYZ" for x in items)

    client.delete("/api/lists/watchlist/XYZ")
    r2 = client.get("/api/lists/watchlist")
    assert r2.json()["items"] == []


def test_list_kind_unique_constraint(client, test_db):
    client.post("/api/lists/favorites/ABC")
    client.post("/api/lists/favorites/ABC")
    n = test_db.query(models.TickerListEntry).filter(models.TickerListEntry.list_kind == "favorite").count()
    assert n == 1
