from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base, run_sqlite_migrations
from .api.endpoints import transactions, portfolio

# Initialize DB
Base.metadata.create_all(bind=engine)
run_sqlite_migrations()

app = FastAPI(title="PortfolioTracker API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transactions.router, prefix="/api")
app.include_router(portfolio.router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}
