import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from ..database import Base
from ..main import app
from ..api.endpoints.transactions import get_db as get_db_trans
from ..api.endpoints.portfolio import get_db as get_db_port
from ..api.endpoints.settings import get_db as get_db_settings
from ..api.endpoints.lists import get_db as get_db_lists
from ..api.endpoints.stock import get_db as get_db_stock
from unittest.mock import patch
from decimal import Decimal

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    app.dependency_overrides[get_db_trans] = override_get_db
    app.dependency_overrides[get_db_port] = override_get_db
    app.dependency_overrides[get_db_settings] = override_get_db
    app.dependency_overrides[get_db_lists] = override_get_db
    app.dependency_overrides[get_db_stock] = override_get_db
    
    # Mock market service and skip live Yahoo price-bounds checks
    with patch("app.api.endpoints.transactions.market.get_asset_name", return_value="Mock Asset"), \
         patch("app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.6")), \
         patch("app.api.endpoints.transactions.verify_buy_sell_price", lambda *args, **kwargs: None):
        with TestClient(app) as c:
            yield c
    app.dependency_overrides.clear()
