import json
import logging
import urllib.error
import urllib.parse
import urllib.request

import yfinance as yf
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import List, Dict, Optional, Tuple
import pandas as pd
from sqlalchemy.orm import Session
from .. import crud, models
from ..currency import normalize_currency

logger = logging.getLogger(__name__)


def _scalar_from_ohlc(val) -> Optional[float]:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, pd.Series):
        val = val.iloc[0]
    try:
        f = float(val)
        if pd.isna(f):
            return None
        return f
    except (TypeError, ValueError):
        return None


def get_asset_name(ticker: str) -> str:
    """Fetch the long name of a ticker from yfinance."""
    try:
        t = yf.Ticker(ticker)
        # info can be slow, but it's the most reliable for name
        name = t.info.get("longName") or t.info.get("shortName") or ticker
        return name
    except Exception:
        return ticker

def get_historical_fx(currency: str, trade_date: datetime.date) -> Decimal:
    """Fetch the historical FX rate for a currency to ILS for a specific date."""
    currency = normalize_currency(currency or "")
    if currency in ("ILS", "ILA"):
        return Decimal("1.0")
    
    ticker_symbol = f"{currency}ILS=X"
    try:
        # Fetch data for the specific day
        # We fetch a small range to ensure we get a closing price
        start_date = trade_date
        end_date = trade_date + timedelta(days=3) # Weekends/holidays fallback
        
        data = yf.download(ticker_symbol, start=start_date.strftime("%Y-%m-%d"), 
                           end=end_date.strftime("%Y-%m-%d"), progress=False)
        
        if not data.empty:
            # Use the first available Close price
            rate = data["Close"].iloc[0]
            # Handle potential Series/Scalar from yfinance/Pandas versions
            if isinstance(rate, pd.Series):
                rate = rate.iloc[0]
            return Decimal(str(float(rate)))
    except Exception as e:
        print(f"Error fetching FX for {ticker_symbol}: {e}")
    
    # Fallback to a reasonable default or raise error?
    # For now, let's return 1.0 or raise an exception to be handled by caller
    return Decimal("1.0")

class MarketService:
    @staticmethod
    def fetch_splits_for_ticker(db: Session, ticker: str) -> List[Tuple[date, Decimal]]:
        """
        Load split events from yfinance for one symbol.
        Returns (split_date, ratio) with Yahoo multiplicative factor; empty on error or no data.
        """
        _ = db  # reserved for future session-scoped caching
        sym = (ticker or "").strip().upper()
        if not sym:
            return []
        try:
            t = yf.Ticker(sym)
            s = t.splits
            if s is None or (hasattr(s, "empty") and s.empty):
                return []
            out: List[Tuple[date, Decimal]] = []
            for idx, val in s.items():
                d = idx.date() if hasattr(idx, "date") else idx
                if not isinstance(d, date):
                    continue
                try:
                    f = float(val)
                    if pd.isna(f):
                        continue
                    out.append((d, Decimal(str(f))))
                except (TypeError, ValueError):
                    continue
            return out
        except Exception as e:
            logger.warning("yfinance splits fetch failed for %s: %s", sym, e)
            return []

    @staticmethod
    def ensure_splits_cached(
        db: Session,
        tickers: List[str],
        max_age_days: int = 7,
    ) -> List[str]:
        """
        Refresh cached splits when missing or stale. Returns user-safe warning strings per failed ticker.
        """
        warnings: List[str] = []
        now = datetime.utcnow()
        cutoff = now - timedelta(days=max_age_days)
        seen = set()

        for raw in tickers:
            t = (raw or "").strip().upper()
            if not t or t == "CASH":
                continue
            if t in seen:
                continue
            seen.add(t)

            rows = db.query(models.StockSplit).filter(models.StockSplit.ticker == t).all()
            meta_ts = crud.get_splits_cache_refreshed_at(db, t)
            last_refresh: Optional[datetime] = None
            if rows:
                last_refresh = max(r.fetched_at for r in rows if r.fetched_at)
            if meta_ts and (last_refresh is None or meta_ts > last_refresh):
                last_refresh = meta_ts
            elif last_refresh is None:
                last_refresh = meta_ts

            if last_refresh is not None and last_refresh >= cutoff:
                continue

            try:
                splits = MarketService.fetch_splits_for_ticker(db, t)
            except Exception as e:
                logger.warning("ensure_splits_cached: unexpected error for %s: %s", t, e)
                warnings.append(f"Unable to refresh stock splits for {t}.")
                continue

            try:
                if splits:
                    crud.upsert_stock_splits(db, t, splits, now)
                crud.set_splits_cache_refreshed_at(db, t, now)
            except Exception as e:
                logger.warning("ensure_splits_cached: upsert failed for %s: %s", t, e)
                warnings.append(f"Unable to save stock splits for {t}.")

        return warnings

    @staticmethod
    def fetch_live_prices(tickers: List[str]) -> Dict[str, Dict[str, Decimal]]:
        """Fetch regularMarketPrice and previousClose for a list of tickers."""
        results = {}
        if not tickers:
            return results
        
        try:
            # Using yf.Tickers to fetch multiple at once
            # Clean and normalize tickers
            tickers = [t.strip().upper() for t in tickers if t.strip()]
            if not tickers:
                return results
                
            t_group = yf.Tickers(" ".join(tickers))
            for ticker_symbol in tickers:
                # yfinance returns ticker objects in uppercase usually
                t = t_group.tickers.get(ticker_symbol)
                if not t:
                    continue
                    
                try:
                    # try fast_info first
                    price = None
                    prev_close = None
                    quote_ccy = None

                    try:
                        fi = t.fast_info
                        price = fi.get("last_price")
                        prev_close = fi.get("previous_close")
                        quote_ccy = fi.get("currency")
                    except Exception:
                        pass

                    # Fallback to info if fast_info fails or missing data
                    if price is None or prev_close is None or not quote_ccy:
                        try:
                            info = t.info
                            price = price or info.get("regularMarketPrice")
                            prev_close = prev_close or info.get("previousClose")
                            quote_ccy = quote_ccy or info.get("currency")
                        except Exception:
                            pass

                    if quote_ccy:
                        quote_ccy = str(quote_ccy).strip().upper()
                        if quote_ccy == "ILS":
                            quote_ccy = "ILA"

                    if price is not None and prev_close is not None:
                        results[ticker_symbol] = {
                            "price": Decimal(str(float(price))),
                            "yesterday_close": Decimal(str(float(prev_close))),
                            "quote_currency": quote_ccy,
                        }
                except Exception as e:
                    print(f"Error fetching data for {ticker_symbol}: {e}")
        except Exception as e:
            print(f"Error fetching tickers group: {e}")
            
        return results

    @staticmethod
    def fetch_fx_rate(currency: str, base: str = "ILS") -> Optional[Dict[str, Decimal]]:
        """Fetch the latest FX rate for a currency pair."""
        cu = (currency or "").strip().upper()
        if cu == base or (cu == "ILA" and base == "ILS"):
            return {"price": Decimal("1.0"), "yesterday_close": Decimal("1.0")}
        
        ticker_symbol = f"{cu}{base}=X"
        res = MarketService.fetch_live_prices([ticker_symbol])
        return res.get(ticker_symbol)

    @staticmethod
    def update_prices_cache(db: Session, tickers: List[str], force: bool = False) -> bool:
        """Update the market_prices table for the given tickers if rate limit allows."""
        now = datetime.utcnow()
        if not force:
            last_refresh = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == "last_market_refresh").first()
            if last_refresh:
                try:
                    last_time = datetime.fromisoformat(last_refresh.value)
                    if (now - last_time) < timedelta(seconds=15):
                        return False # Rate limited
                except (ValueError, TypeError):
                    pass # Invalid timestamp, ignore and proceed
        
        if not tickers:
            # Still update the refresh time even if no tickers, or just return?
            # Let's just return True if no work to do
            return True

        # Fetch live data
        live_data = MarketService.fetch_live_prices(tickers)
        
        for ticker, data in live_data.items():
            db_price = db.query(models.MarketPrice).filter(models.MarketPrice.ticker == ticker).first()
            qcc = data.get("quote_currency")
            if db_price:
                db_price.price = data["price"]
                db_price.yesterday_close = data["yesterday_close"]
                db_price.last_updated = now
                if qcc:
                    db_price.quote_currency = qcc
            else:
                db_price = models.MarketPrice(
                    ticker=ticker,
                    price=data["price"],
                    yesterday_close=data["yesterday_close"],
                    quote_currency=qcc,
                    last_updated=now,
                )
                db.add(db_price)
        
        # Update metadata
        last_refresh = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == "last_market_refresh").first()
        if not last_refresh:
            last_refresh = models.SystemMetadata(key="last_market_refresh", value=now.isoformat())
            db.add(last_refresh)
        else:
            last_refresh.value = now.isoformat()
            last_refresh.last_updated = now
            
        db.commit()
        return True

    @staticmethod
    def get_historical_prices_batch(tickers: List[str], start_date: datetime.date, end_date: datetime.date) -> Dict[datetime.date, Dict[str, Decimal]]:
        """Fetch historical prices for a list of tickers between two dates in a single yfinance download call."""
        if not tickers:
            return {}
        
        try:
            # Clean and normalize tickers
            tickers = [t.strip().upper() for t in tickers if t.strip()]
            if not tickers:
                return {}
            
            # yfinance end_date is exclusive, add 1 day to include end_date
            actual_end = end_date + timedelta(days=1)
            
            data = yf.download(
                " ".join(tickers),
                start=start_date.strftime("%Y-%m-%d"),
                end=actual_end.strftime("%Y-%m-%d"),
                progress=False,
                group_by='ticker'
            )
            
            if data.empty:
                return {}
            
            results = {}
            for d in data.index:
                d_date = d.date()
                results[d_date] = {}
                for ticker in tickers:
                    try:
                        # Handle both MultiIndex and simple columns
                        if isinstance(data.columns, pd.MultiIndex):
                            price = data[ticker]['Close'].loc[d]
                        else:
                            price = data['Close'].loc[d]
                        
                        if pd.notna(price):
                            results[d_date][ticker] = Decimal(str(float(price)))
                    except (KeyError, ValueError, AttributeError):
                        continue
            return results
        except Exception as e:
            print(f"Error fetching historical prices batch: {e}")
            return {}

    @staticmethod
    def get_quote_currency(ticker: str) -> Optional[str]:
        """Yahoo Finance quote currency for the instrument (e.g. USD, ILS)."""
        sym = ticker.strip().upper()
        if not sym:
            return None
        try:
            t = yf.Ticker(sym)
            c = t.info.get("currency")
            if c:
                return str(c).upper()
        except Exception:
            pass
        return None

    @staticmethod
    def get_daily_low_high(ticker: str, trade_date: date) -> Optional[Tuple[Decimal, Decimal]]:
        """
        Session Low and High for trade_date from Yahoo Finance.
        For trade_date == date.today(), prefers live session day_low/day_high, then today's daily bar.
        """
        sym = ticker.strip().upper()
        if not sym:
            return None

        today = date.today()
        t = yf.Ticker(sym)

        if trade_date == today:
            try:
                fi = t.fast_info
                dl = fi.get("day_low") or fi.get("dayLow")
                dh = fi.get("day_high") or fi.get("dayHigh")
                low_f = _scalar_from_ohlc(dl)
                high_f = _scalar_from_ohlc(dh)
                if low_f is not None and high_f is not None and low_f <= high_f:
                    return (Decimal(str(low_f)), Decimal(str(high_f)))
            except Exception:
                pass

        try:
            actual_end = trade_date + timedelta(days=1)
            data = yf.download(
                sym,
                start=trade_date.strftime("%Y-%m-%d"),
                end=actual_end.strftime("%Y-%m-%d"),
                progress=False,
                auto_adjust=False,
            )
            if not data.empty:
                for idx in data.index:
                    row_date = idx.date() if hasattr(idx, "date") else idx
                    if row_date != trade_date:
                        continue
                    if isinstance(data.columns, pd.MultiIndex):
                        try:
                            low_v = data[sym]["Low"].loc[idx]
                            high_v = data[sym]["High"].loc[idx]
                        except (KeyError, TypeError, AttributeError):
                            try:
                                low_v = data["Low"].loc[idx]
                                high_v = data["High"].loc[idx]
                            except (KeyError, TypeError):
                                continue
                    else:
                        low_v = data["Low"].loc[idx]
                        high_v = data["High"].loc[idx]
                    low_f = _scalar_from_ohlc(low_v)
                    high_f = _scalar_from_ohlc(high_v)
                    if low_f is not None and high_f is not None and low_f <= high_f:
                        return (Decimal(str(low_f)), Decimal(str(high_f)))
        except Exception as e:
            print(f"Error fetching OHLC for {sym} on {trade_date}: {e}")

        if trade_date == today:
            try:
                hist = t.history(period="5d", interval="1d", auto_adjust=False)
                if not hist.empty:
                    last_idx = hist.index[-1]
                    last_d = last_idx.date() if hasattr(last_idx, "date") else last_idx
                    if last_d == today:
                        low_f = _scalar_from_ohlc(hist["Low"].iloc[-1])
                        high_f = _scalar_from_ohlc(hist["High"].iloc[-1])
                        if low_f is not None and high_f is not None and low_f <= high_f:
                            return (Decimal(str(low_f)), Decimal(str(high_f)))
            except Exception as e:
                print(f"Error fetching today OHLC fallback for {sym}: {e}")

        return None

    _YAHOO_SEARCH_URL = "https://query2.finance.yahoo.com/v1/finance/search"

    @staticmethod
    def search_symbols(query: str, limit: int = 15) -> List[Dict[str, str]]:
        """
        Search Yahoo Finance for equities/ETFs matching query (ticker or company name).
        Returns dicts: symbol, name, exchange.
        """
        q = (query or "").strip()
        if not q:
            return []

        limit = max(1, min(int(limit), 25))
        params = urllib.parse.urlencode(
            {"q": q, "quotesCount": str(limit), "newsCount": 0, "listsCount": 0}
        )
        url = f"{MarketService._YAHOO_SEARCH_URL}?{params}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; PortfolioTracker/1.0)",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                payload = json.loads(resp.read().decode())
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as e:
            print(f"Yahoo symbol search failed: {e}")
            return []

        out: List[Dict[str, str]] = []
        for item in payload.get("quotes") or []:
            qt = (item.get("quoteType") or "").upper()
            if qt not in ("EQUITY", "ETF"):
                continue
            sym = item.get("symbol")
            if not sym or not isinstance(sym, str):
                continue
            sym = sym.strip().upper()
            name = item.get("longname") or item.get("shortname") or sym
            if not isinstance(name, str):
                name = sym
            ex = item.get("exchDisp") or item.get("exchange") or ""
            if not isinstance(ex, str):
                ex = str(ex)
            out.append({"symbol": sym, "name": name.strip(), "exchange": ex.strip()})
            if len(out) >= limit:
                break
        return out

    @staticmethod
    def fetch_stock_detail(ticker: str) -> Dict[str, object]:
        """
        Snapshot of quote and company metadata from Yahoo/`yfinance` `.info`.
        Values are in the instrument's quote currency unless noted.
        """
        sym = (ticker or "").strip().upper()
        empty: Dict[str, object] = {
            "ticker": sym,
            "name": "",
            "exchange": "",
            "industry": "",
            "sector": "",
            "country": "",
            "quote_currency": "",
            "current_price": None,
            "previous_close": None,
            "day_change": None,
            "day_change_pct": None,
            "market_cap": None,
            "week_52_high": None,
            "week_52_low": None,
            "description": "",
        }
        if not sym or sym == "CASH":
            return empty

        try:
            t = yf.Ticker(sym)
            info = t.info
            if not info or not isinstance(info, dict):
                info = {}
        except Exception as e:
            logger.warning("yfinance info failed for %s: %s", sym, e)
            info = {}

        def to_dec(val) -> Optional[Decimal]:
            if val is None:
                return None
            try:
                f = float(val)
                if isinstance(val, float) and pd.isna(f):
                    return None
                return Decimal(str(f))
            except (TypeError, ValueError):
                return None

        name = info.get("longName") or info.get("shortName") or sym
        cur = info.get("regularMarketPrice") or info.get("currentPrice") or info.get("postMarketPrice")
        prev = info.get("previousClose") or info.get("regularMarketPreviousClose")
        chg = info.get("regularMarketChange")
        chgp = info.get("regularMarketChangePercent")
        if chgp is not None:
            try:
                chgp = float(chgp)
                if isinstance(info.get("regularMarketChangePercent"), str) and "%" in str(
                    info.get("regularMarketChangePercent")
                ):
                    pass
            except (TypeError, ValueError):
                chgp = None
        if chg is None and cur is not None and prev is not None:
            try:
                chg = float(cur) - float(prev)
            except (TypeError, ValueError):
                chg = None
        if chgp is None and prev not in (None, 0) and chg is not None:
            try:
                chgp = (float(chg) / float(prev)) * 100.0
            except (TypeError, ValueError, ZeroDivisionError):
                chgp = None

        desc = info.get("longBusinessSummary") or ""
        if not isinstance(desc, str):
            desc = str(desc) if desc else ""

        qcur = info.get("currency") or info.get("financialCurrency") or ""
        if isinstance(qcur, str):
            qcur = qcur.strip().upper()
        else:
            qcur = ""

        ex = info.get("fullExchangeName") or info.get("exchange") or ""
        if not isinstance(ex, str):
            ex = str(ex) if ex else ""

        ind = info.get("industry") or ""
        sec = info.get("sector") or ""
        country = info.get("country") or ""
        if not isinstance(ind, str):
            ind = str(ind) if ind else ""
        if not isinstance(sec, str):
            sec = str(sec) if sec else ""
        if not isinstance(country, str):
            country = str(country) if country else ""

        return {
            "ticker": sym,
            "name": str(name).strip() if name else sym,
            "exchange": ex.strip(),
            "industry": ind.strip(),
            "sector": sec.strip(),
            "country": country.strip(),
            "quote_currency": qcur,
            "current_price": to_dec(cur),
            "previous_close": to_dec(prev),
            "day_change": to_dec(chg),
            "day_change_pct": to_dec(chgp),
            "market_cap": to_dec(info.get("marketCap")),
            "week_52_high": to_dec(info.get("fiftyTwoWeekHigh")),
            "week_52_low": to_dec(info.get("fiftyTwoWeekLow")),
            "description": desc.strip(),
        }

    @staticmethod
    def get_historical_fx_batch(currencies: List[str], start_date: datetime.date, end_date: datetime.date) -> Dict[datetime.date, Dict[str, Decimal]]:
        """Fetch historical FX rates for multiple currencies to ILS."""
        skip = frozenset({"ILS", "ILA"})
        currencies = list(set([c.upper() for c in currencies if c.upper() not in skip]))
        fx_tickers = [f"{c}ILS=X" for c in currencies]
        
        # We need some ticker to get the valid trading dates
        proxy_tickers = fx_tickers if fx_tickers else ["USDILS=X"]
        raw_prices = MarketService.get_historical_prices_batch(proxy_tickers, start_date, end_date)
        
        results = {}
        for d_date, prices in raw_prices.items():
            results[d_date] = {"ILS": Decimal("1.0"), "ILA": Decimal("1.0")}
            for ticker, price in prices.items():
                if ticker.endswith("ILS=X"):
                    currency = ticker.replace("ILS=X", "")
                    results[d_date][currency] = price
        
        return results
