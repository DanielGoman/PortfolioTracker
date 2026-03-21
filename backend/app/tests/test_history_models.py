from datetime import date
from decimal import Decimal

from ..models import PortfolioHistory
import pytest
from sqlalchemy.exc import IntegrityError

def test_create_portfolio_history(test_db):
    history_entry = PortfolioHistory(
        date=date(2023, 1, 1),
        total_value_ils=Decimal("1000.50"),
        total_pnl_ils=Decimal("0"),
    )
    test_db.add(history_entry)
    test_db.commit()
    test_db.refresh(history_entry)

    assert history_entry.date == date(2023, 1, 1)
    assert history_entry.total_value_ils == Decimal("1000.50")

def test_unique_date_constraint(test_db):
    history_entry1 = PortfolioHistory(
        date=date(2023, 1, 1),
        total_value_ils=Decimal("1000.50"),
        total_pnl_ils=Decimal("0"),
    )
    test_db.add(history_entry1)
    test_db.commit()

    history_entry2 = PortfolioHistory(
        date=date(2023, 1, 1),
        total_value_ils=Decimal("2000.00"),
        total_pnl_ils=Decimal("0"),
    )
    test_db.add(history_entry2)
    with pytest.raises(IntegrityError):
        test_db.commit()
