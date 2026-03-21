from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base, run_sqlite_migrations
from .api.endpoints import transactions, portfolio, market, settings, lists, search, stock

# Initialize DB
Base.metadata.create_all(bind=engine)
run_sqlite_migrations()

app = FastAPI(title="PortfolioTracker API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    # Any Vite port (or other local dev servers) when the UI calls the API directly.
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transactions.router, prefix="/api")
app.include_router(portfolio.router, prefix="/api")
app.include_router(market.router, prefix="/api")
app.include_router(settings.router, prefix="/api")
app.include_router(lists.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(stock.router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}
