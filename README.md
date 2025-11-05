# Stock Market Dashboard with Prediction

This project shows stock market price trends in a simple dashboard.  
It collects real stock data, calculates useful insights, and displays them visually.  
It also predicts the next day’s closing price using a basic Machine Learning model.

---

## 🧠 What This Project Does

1. **Collects stock data** for companies like INFY, TCS, RELIANCE, HDFC BANK, and ITC.
2. **Cleans the data** into a proper format.
3. **Calculates useful metrics**, such as:
   - Daily Return
   - 7-Day Moving Average
   - 52-Week High & Low
   - Volatility (how much the price moves)
4. **Predicts the next day’s closing price** using Linear Regression.
5. **Shows everything in one dashboard** where:
   - You click a company name on the left
   - A chart appears on the right
   - The predicted price is shown as a yellow dot

---

## 🔄 Data Processing (Very Simple Explanation)

The file **`data_ingest.py`** does all the data work:

| Step | What Happens | Why |
|------|-------------|-----|
| Fetch Data | Data is downloaded from `yfinance` | No API key needed |
| Clean Data | Fixes inconsistent columns | Makes data usable |
| Calculate Metrics | Computes trends and ranges | Helps analysis |
| Add Volatility | Shows riskiness of stock | Helps compare stocks |
| Predict Next Price | Based on previous 7 days of prices | Gives future insight |
| Save to `stocks.db` | Stores final data in SQLite database | Used by backend and UI |

---

## 🌐 Backend API (FastAPI)

Start Backend Server: uvicorn app:app --reload

Then you can use:

| Endpoint | Purpose |
|---------|---------|
| `/companies` | Shows available companies |
| `/data/{symbol}` | Shows last 30 days price + prediction |
| `/summary/{symbol}` | Shows 52-week high/low + average close |
| `/compare?symbol1=A&symbol2=B` | (Optional feature) Compare two stocks |
| `/docs` | Open Swagger UI (API testing panel) |

---

## 📊 Dashboard (User Interface)

Open in browser:http://127.0.0.1:8000/static

Features:
- Company list on left
- Chart on right
- Yellow dot = **Predicted next-day closing price**
- Buttons to change view (30 days or 90 days)
- Summary text showing High/Low/Average

Dashboard uses **Chart.js** → simple and lightweight.

---

## 🏁 How to Run the Whole Project

### 1️⃣ Build the dataset

python data_ingest.py

### 2️⃣ Start the server
uvicorn app:app --reload

### 3️⃣ Open dashboard
http://127.0.0.1:8000/static

Done ✅

---

## 🤖 Machine Learning Model (Explained Simply)

The model looks at the **last 7 days of closing prices**.  
It detects the pattern in the prices and predicts the **next day’s closing price**.  
This prediction is displayed as a **highlighted yellow point on the chart**.

---

## ✅ Why This Project is Strong

- Uses **real data**
- Has **backend + frontend**
- Includes **data analysis + ML prediction**
- Looks clean and is easy to explain
- Can also be **Dockerized and deployed**


---


---
### END OF README.md
