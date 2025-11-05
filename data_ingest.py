import yfinance as yf
import pandas as pd
import math
from datetime import datetime, timedelta
import sqlite3
import os
import numpy as np
from sklearn.linear_model import LinearRegression


os.makedirs("data", exist_ok=True)
DB_PATH = os.path.join("data", "stocks.db")

# NSE stock list (Name, YFinance Symbol)
TICKERS = [
    ("INFY", "INFY.NS"),
    ("TCS", "TCS.NS"),
    ("RELIANCE", "RELIANCE.NS"),
    ("HDFCBANK", "HDFCBANK.NS"),
    ("ITC", "ITC.NS"),
]

def fetch_data(symbol):
    end = datetime.today()
    start = end - timedelta(days=500)
    raw = yf.download(symbol, start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), progress=False)
    return raw


def clean_data(raw):
    df = raw.copy()
    if df is None or df.empty:
        raise ValueError("No data fetched")

    # Reset date index to column
    df = df.reset_index()

   
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = ["_".join([str(i) for i in col if i]) for col in df.columns]

    # Normalize column names
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]

    # Standardize date column
    for c in df.columns:
        if "date" in c:
            df.rename(columns={c: "date"}, inplace=True)
            break
    df["date"] = pd.to_datetime(df["date"]).dt.date

    # Auto-detect OHLC
    def pick(col):
        for c in df.columns:
            if col in c:
                return c
        return None

    open_col = pick("open")
    close_col = pick("close") or pick("adj_close")
    high_col = pick("high")
    low_col = pick("low")
    volume_col = pick("volume") or pick("vol")

    if close_col is None:
        raise KeyError("Close price not found")

    if open_col is None:
        open_col = close_col  # fallback safe

    df = df.rename(columns={
        open_col: "open",
        close_col: "close",
        high_col: "high" if high_col else None,
        low_col: "low" if low_col else None,
        volume_col: "volume" if volume_col else None,
    })

    df = df.dropna(subset=["open", "close"])
    return df


def add_metrics(df):
    df["daily_return"] = (df["close"] - df["open"]) / df["open"]
    df["ma7_close"] = df["close"].rolling(7, min_periods=1).mean()
    df["hi_52w"] = df["close"].rolling(252, min_periods=1).max()
    df["lo_52w"] = df["close"].rolling(252, min_periods=1).min()
    return df


def add_volatility(df):
    rolling_std = df["daily_return"].rolling(30, min_periods=10).std()
    df["volatility_score"] = rolling_std * math.sqrt(252)
    return df


def add_prediction(df):
    df = df.copy()
    closes = df["close"].values

    if len(closes) < 8:
        df["predicted_close"] = None
        return df

    X = []
    y = []
    for i in range(len(closes) - 7):
        X.append(closes[i:i+7])
        y.append(closes[i+7])

    X = np.array(X)
    y = np.array(y)

    model = LinearRegression()
    model.fit(X, y)

    last7 = closes[-7:].reshape(1, -1)
    prediction = model.predict(last7)[0]

    df["predicted_close"] = None
    df.loc[df.index[-1], "predicted_close"] = prediction
    return df


def save_to_db(prices, companies):
    with sqlite3.connect(DB_PATH) as conn:
        prices.to_sql("prices", conn, if_exists="replace", index=False)
        pd.DataFrame(companies).to_sql("companies", conn, if_exists="replace", index=False)


def main():
    final_frames = []
    company_list = []

    for name, symbol in TICKERS:
        print(f"⏳ Fetching {name}...")
        raw = fetch_data(symbol)
        df = clean_data(raw)
        df = add_metrics(df)
        df = add_volatility(df)
        df = add_prediction(df)
        df.insert(0, "symbol", name)
        final_frames.append(df)
        company_list.append({"symbol": name})
        print(f"✅ Processed {name}: {len(df)} rows")

    prices_df = pd.concat(final_frames, ignore_index=True)
    save_to_db(prices_df, company_list)

    print("🎉 Data updated successfully! Saved to data/stocks.db")


if __name__ == "__main__":
    main()
