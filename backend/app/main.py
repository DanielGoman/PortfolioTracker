from fastapi import FastAPI
from .database import engine, Base
from .api.endpoints import transactions, portfolio

# Initialize DB
Base.metadata.create_all(bind=engine)

app = FastAPI(title="PortfolioTracker API")

app.include_router(transactions.router, prefix="/api")
app.include_router(portfolio.router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}
