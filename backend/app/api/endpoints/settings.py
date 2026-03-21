from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ... import crud, schemas
from ...database import SessionLocal

router = APIRouter(prefix="/settings", tags=["settings"])

DEFAULT_SELL_TAX_KEY = "default_sell_tax_rate"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=schemas.SettingsResponse)
def read_settings(db: Session = Depends(get_db)):
    raw = crud.get_setting_value(db, DEFAULT_SELL_TAX_KEY)
    if raw is None or raw == "":
        return schemas.SettingsResponse(default_sell_tax_rate=Decimal("0"))
    try:
        return schemas.SettingsResponse(default_sell_tax_rate=Decimal(str(raw)))
    except Exception:
        return schemas.SettingsResponse(default_sell_tax_rate=Decimal("0"))


@router.post("/", response_model=schemas.SettingsResponse)
def update_settings(body: schemas.SettingsUpdate, db: Session = Depends(get_db)):
    current = read_settings(db)
    rate = body.default_sell_tax_rate
    if rate is None:
        return current
    if rate < 0 or rate > 1:
        raise HTTPException(status_code=422, detail="default_sell_tax_rate must be between 0 and 1")
    crud.set_setting_value(db, DEFAULT_SELL_TAX_KEY, str(rate))
    return schemas.SettingsResponse(default_sell_tax_rate=rate)
