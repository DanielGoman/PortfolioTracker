from sqlalchemy import create_engine, text, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./portfolio.db"

# connect_args={"check_same_thread": False} is needed only for SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def run_sqlite_migrations() -> None:
    """Lightweight schema updates for existing SQLite files (no Alembic)."""
    if engine.dialect.name != "sqlite":
        return
    insp = inspect(engine)
    if insp.has_table("portfolio_history"):
        cols = {c["name"] for c in insp.get_columns("portfolio_history")}
        if "total_pnl_ils" not in cols:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE portfolio_history ADD COLUMN total_pnl_ils NUMERIC(18,4) NOT NULL DEFAULT 0"
                    )
                )

    if insp.has_table("transactions"):
        # Legacy rows stored shekel major unit as currency=ILS; app now stores agorot as ILA.
        with engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE transactions SET price = price * 100, currency = 'ILA' "
                    "WHERE UPPER(TRIM(currency)) = 'ILS'"
                )
            )

    insp = inspect(engine)
    if not insp.has_table("stock_splits"):
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE stock_splits (
                        id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                        ticker VARCHAR NOT NULL,
                        split_date DATE NOT NULL,
                        ratio NUMERIC(18, 8) NOT NULL,
                        fetched_at DATETIME NOT NULL,
                        CONSTRAINT uq_stock_splits_ticker_date UNIQUE (ticker, split_date)
                    )
                    """
                )
            )
            conn.execute(text("CREATE INDEX ix_stock_splits_ticker ON stock_splits (ticker)"))

    insp = inspect(engine)
    if insp.has_table("transactions"):
        cols = {c["name"] for c in insp.get_columns("transactions")}
        with engine.begin() as conn:
            if "commission" not in cols:
                conn.execute(
                    text("ALTER TABLE transactions ADD COLUMN commission NUMERIC(18,4)")
                )
            if "tax" not in cols:
                conn.execute(text("ALTER TABLE transactions ADD COLUMN tax NUMERIC(18,4)"))

    insp = inspect(engine)
    if not insp.has_table("app_settings"):
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE app_settings (
                        key VARCHAR NOT NULL PRIMARY KEY,
                        value VARCHAR NOT NULL,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
            )

    insp = inspect(engine)
    if not insp.has_table("ticker_list_entries"):
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE ticker_list_entries (
                        id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                        ticker VARCHAR NOT NULL,
                        list_kind VARCHAR NOT NULL,
                        CONSTRAINT uq_ticker_list_kind UNIQUE (ticker, list_kind)
                    )
                    """
                )
            )
            conn.execute(
                text("CREATE INDEX ix_ticker_list_entries_ticker ON ticker_list_entries (ticker)")
            )
            conn.execute(
                text("CREATE INDEX ix_ticker_list_entries_kind ON ticker_list_entries (list_kind)")
            )

    insp = inspect(engine)
    if insp.has_table("market_prices"):
        mpc = {c["name"] for c in insp.get_columns("market_prices")}
        if "quote_currency" not in mpc:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE market_prices ADD COLUMN quote_currency VARCHAR(8)"))
