# app.py
from datetime import date, timedelta
from collections import defaultdict
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from db import get_conn

# ---- Swagger metadata ----
api_description = """
Stock Data Intelligence API

- **/companies**: List available symbols  
- **/data/{symbol}**: Last 30 days of data (OHLCV + metrics)  
- **/summary/{symbol}**: 52-week High/Low and Average Close  
- **/compare?symbol1=&symbol2=**: Compare two symbols (bonus)
"""

tags_metadata = [
    {"name": "companies", "description": "List available company symbols."},
    {"name": "data", "description": "Timeseries data and summaries for a symbol."},
    {"name": "compare", "description": "Compare two symbols over a recent window."},
]

app = FastAPI(
    title="Stock Data Intelligence API",
    description=api_description,
    version="1.0.0",
    contact={"name": "Your Name"},
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---- Pydantic response models (for clean Swagger) ----
class PriceRow(BaseModel):
    date: str
    open: float
    high: Optional[float] = None
    low: Optional[float] = None
    close: float
    volume: Optional[float] = None
    daily_return: Optional[float] = None
    ma7_close: Optional[float] = None
    hi_52w: Optional[float] = None
    lo_52w: Optional[float] = None
    volatility_score: Optional[float] = None

class SummaryOut(BaseModel):
    symbol: str
    hi_52w: float
    lo_52w: float
    avg_close: float

class CompareSeries(BaseModel):
    date: str
    close: float

class CompareOut(BaseModel):
    symbol1: str
    data1: List[CompareSeries]
    symbol2: str
    data2: List[CompareSeries]
    days: int

# ---- Endpoints ----

@app.get("/", include_in_schema=False)
def root():
    return {"ok": True, "message": "See /docs for API docs and /static for UI."}

@app.get("/companies", tags=["companies"], response_model=List[str])
def companies():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT symbol FROM companies ORDER BY symbol"
        ).fetchall()
    return [r["symbol"] for r in rows]

@app.get("/data/{symbol}", tags=["data"], response_model=List[PriceRow])
def data_last_30(symbol: str):
    """Return last 30 calendar days of rows for the symbol."""
    since = (date.today() - timedelta(days=30)).isoformat()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT date, open, high, low, close, volume,
                   daily_return, ma7_close, hi_52w, lo_52w, volatility_score
            FROM prices
            WHERE symbol = ? AND date >= ?
            ORDER BY date ASC
            """,
            (symbol.upper(), since),
        ).fetchall()
    if not rows:
        raise HTTPException(404, detail="Symbol not found or no data in last 30 days")
    return [dict(r) for r in rows]

@app.get("/summary/{symbol}", tags=["data"], response_model=SummaryOut)
def summary(symbol: str):
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT MAX(hi_52w) AS hi_52w,
                   MIN(lo_52w) AS lo_52w,
                   AVG(close)  AS avg_close
            FROM prices
            WHERE symbol = ?
            """,
            (symbol.upper(),),
        ).fetchone()
    if not row or row["avg_close"] is None:
        raise HTTPException(404, detail="Symbol not found")
    return {
        "symbol": symbol.upper(),
        "hi_52w": float(row["hi_52w"]),
        "lo_52w": float(row["lo_52w"]),
        "avg_close": float(row["avg_close"]),
    }

@app.get("/compare", tags=["compare"], response_model=CompareOut)
def compare(symbol1: str, symbol2: str, days: int = Query(90, ge=1, le=365)):
    since = (date.today() - timedelta(days=days)).isoformat()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT symbol, date, close
            FROM prices
            WHERE (symbol = ? OR symbol = ?) AND date >= ?
            ORDER BY date ASC
            """,
            (symbol1.upper(), symbol2.upper(), since),
        ).fetchall()
    if not rows:
        raise HTTPException(404, detail="No data for given symbols/window")
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["symbol"]].append({"date": r["date"], "close": r["close"]})
    return {
        "symbol1": symbol1.upper(),
        "data1": grouped.get(symbol1.upper(), []),
        "symbol2": symbol2.upper(),
        "data2": grouped.get(symbol2.upper(), []),
        "days": days,
    }


@app.get("/static", include_in_schema=False)
def static_ui():
    return FileResponse("static/index.html")
