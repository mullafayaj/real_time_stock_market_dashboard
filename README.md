# Real-Time Stock Market Dashboard

A beginner-friendly Python project using **Pandas, Plotly, Requests API and Streamlit**.

## Features
- Search a stock by ticker symbol
- Fetch market data from the Twelve Data API
- Candlestick price chart
- Latest close, open, high and low metrics
- Optional 20-period simple moving average
- Historical data table
- Download data as CSV
- Basic API and network error handling

## 1. Requirements
- Python 3.10 or newer
- Internet connection
- Twelve Data API key

Create a free API key at https://twelvedata.com/

## 2. Open the project
Extract the ZIP file, open the `real_time_stock_dashboard` folder in VS Code, PyCharm, or another editor.

## 3. Create a virtual environment (recommended)

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

## 4. Install libraries
```bash
pip install -r requirements.txt
```

## 5. Run the dashboard
```bash
streamlit run app.py
```

Streamlit will open the dashboard in your browser. Paste your Twelve Data API key into the sidebar and enter a ticker such as `AAPL` or `MSFT`.

## How the project works
1. Streamlit collects the stock symbol and chart settings.
2. Requests sends an HTTP request to Twelve Data.
3. The API returns JSON market data.
4. Pandas converts the JSON values into a DataFrame and prepares numeric columns.
5. Plotly displays an interactive candlestick chart.
6. Streamlit displays metrics, the table, and CSV download.

## Project structure
```text
real_time_stock_dashboard/
├── app.py
├── requirements.txt
└── README.md
```

## Notes
- The app caches API responses for 60 seconds to reduce repeated requests.
- API limits and supported symbols depend on your Twelve Data plan.
- Some exchanges may require an exchange suffix or a specific symbol format. Check the Twelve Data symbol search if a ticker is not recognized.
- Do not publish your API key in GitHub or share it publicly.
- This is an educational project, not investment advice.
