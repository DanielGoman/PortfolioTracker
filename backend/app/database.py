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
    if not insp.has_table("portfolio_history"):
        return
    cols = {c["name"] for c in insp.get_columns("portfolio_history")}
    if "total_pnl_ils" in cols:
        return
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE portfolio_history ADD COLUMN total_pnl_ils NUMERIC(18,4) NOT NULL DEFAULT 0"
            )
        )
