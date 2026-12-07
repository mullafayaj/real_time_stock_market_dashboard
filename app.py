import os
import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime

# -------------------------------------------------
# 1. PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Real-Time Stock Dashboard",
    page_icon="📈",
    layout="wide"
)

API_URL = "https://api.twelvedata.com/time_series"

# -------------------------------------------------
# 2. DASHBOARD TITLE
# -------------------------------------------------

st.title("📈 Real-Time Stock Market Dashboard")

st.caption(
    "An educational dashboard built with Python, "
    "Pandas, Requests, Plotly and Streamlit."
)

# -------------------------------------------------
# 3. SIDEBAR SETTINGS
# -------------------------------------------------

with st.sidebar:

    st.header("Dashboard Settings")

    api_key = st.text_input(
        "Twelve Data API Key",
        value=os.getenv("TWELVE_DATA_API_KEY", ""),
        type="password"
    )

    symbol = st.text_input(
        "Stock Symbol",
        value="AAPL"
    ).strip().upper()

    interval = st.selectbox(
        "Chart Interval",
        ["1min", "5min", "15min", "30min", "1h", "1day"],
        index=5
    )

    outputsize = st.slider(
        "Number of Data Points",
        min_value=30,
        max_value=500,
        value=120,
        step=10
    )

    show_sma = st.checkbox(
        "Show 20-period Moving Average",
        value=True
    )

    refresh = st.button(
        "🔄 Load / Refresh Data",
        use_container_width=True
    )

# -------------------------------------------------
# 4. INSTRUCTIONS
# -------------------------------------------------

st.info(
    "Enter your API key and stock symbol, "
    "then click Load / Refresh Data."
)

if not api_key:

    st.warning(
        "Please enter your Twelve Data API key "
        "in the sidebar."
    )

    st.markdown(
        """
        1. Visit https://twelvedata.com/
        2. Create an account.
        3. Copy your API key.
        4. Paste it into the sidebar.
        """
    )

    st.stop()

if not symbol:

    st.error("Please enter a valid stock symbol.")

    st.stop()

# -------------------------------------------------
# 5. FETCH STOCK DATA
# -------------------------------------------------

@st.cache_data(ttl=60, show_spinner=False)

def get_stock_data(
    stock_symbol,
    stock_interval,
    count,
    key
):

    params = {
        "symbol": stock_symbol,
        "interval": stock_interval,
        "outputsize": count,
        "apikey": key,
        "format": "JSON"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=20
    )

    try:

        payload = response.json()

    except ValueError:

        raise ValueError(
            "Invalid response received from stock API."
        )

    # Check API errors

    if response.status_code != 200 or payload.get("status") == "error":

        message = payload.get(
            "message",
            payload.get("code", response.text)
        )

        raise ValueError(
            f"API Error {response.status_code}: {message}"
        )

    # Check stock data

    if "values" not in payload:

        message = payload.get(
            "message",
            str(payload)
        )

        raise ValueError(
            f"No stock data returned: {message}"
        )

    # Convert API response into DataFrame

    df = pd.DataFrame(payload["values"])

    if df.empty:

        raise ValueError(
            "The API returned an empty dataset."
        )

    # Convert datetime

    if "datetime" not in df.columns:

        raise ValueError(
            "Datetime column is missing."
        )

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        errors="coerce"
    )

    # Convert numeric columns

    for col in ["open", "high", "low", "close", "volume"]:

        if col in df.columns:

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    # Check required columns

    required_columns = [
        "open",
        "high",
        "low",
        "close",
        "datetime"
    ]

    for col in required_columns:

        if col not in df.columns:

            raise ValueError(
                f"Required column missing: {col}"
            )

    # Remove invalid rows

    df = df.dropna(
        subset=["datetime", "open", "high", "low", "close"]
    )

    # Sort data by date

    df = df.sort_values(
        "datetime"
    ).reset_index(drop=True)

    if df.empty:

        raise ValueError(
            "No valid stock records available."
        )

    # Return DataFrame and metadata

    meta = payload.get("meta", {})

    return df, meta


# -------------------------------------------------
# 6. LOAD / REFRESH DATA
# -------------------------------------------------

if refresh:

    st.cache_data.clear()

try:

    with st.spinner(
        f"Fetching {symbol} market data..."
    ):

        data, meta = get_stock_data(
            symbol,
            interval,
            outputsize,
            api_key
        )

    # -------------------------------------------------
    # 7. LATEST STOCK INFORMATION
    # -------------------------------------------------

    latest = data.iloc[-1]

    previous = (
        data.iloc[-2]
        if len(data) > 1
        else latest
    )

    change = (
        latest["close"] - previous["close"]
    )

    change_pct = (
        change / previous["close"] * 100
        if previous["close"] != 0
        else 0
    )

    st.subheader(
        f"{symbol} — {meta.get('name', 'Stock Price')}"
    )

    st.caption(
        f"Last Data Point: {latest['datetime']} | "
        f"Interval: {interval}"
    )

    # -------------------------------------------------
    # 8. STOCK METRICS
    # -------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Latest Close",
        f"{latest['close']:,.2f}",
        f"{change:+,.2f} ({change_pct:+.2f}%)"
    )

    c2.metric(
        "Open",
        f"{latest['open']:,.2f}"
    )

    c3.metric(
        "Day High",
        f"{latest['high']:,.2f}"
    )

    c4.metric(
        "Day Low",
        f"{latest['low']:,.2f}"
    )

    # -------------------------------------------------
    # 9. CANDLESTICK CHART
    # -------------------------------------------------

    chart = go.Figure()

    chart.add_trace(
        go.Candlestick(
            x=data["datetime"],
            open=data["open"],
            high=data["high"],
            low=data["low"],
            close=data["close"],
            name="Stock Price"
        )
    )

    # 20-period moving average

    if show_sma and len(data) >= 20:

        data["SMA_20"] = (
            data["close"]
            .rolling(window=20)
            .mean()
        )

        chart.add_trace(
            go.Scatter(
                x=data["datetime"],
                y=data["SMA_20"],
                mode="lines",
                name="20-Period SMA"
            )
        )

    chart.update_layout(
        title=f"{symbol} Stock Price Chart",
        xaxis_title="Date / Time",
        yaxis_title="Stock Price",
        xaxis_rangeslider_visible=False,
        height=550,
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )

    # -------------------------------------------------
    # 10. HISTORICAL STOCK DATA
    # -------------------------------------------------

    st.subheader("Historical Market Data")

    display_data = data.sort_values(
        "datetime",
        ascending=False
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    # -------------------------------------------------
    # 11. DOWNLOAD CSV
    # -------------------------------------------------

    csv = display_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Data as CSV",
        data=csv,
        file_name=f"{symbol.lower()}_stock_data.csv",
        mime="text/csv"
    )

# -------------------------------------------------
# 12. ERROR HANDLING
# -------------------------------------------------

except requests.exceptions.Timeout:

    st.error(
        "Request timed out. Please try again."
    )

except requests.exceptions.RequestException as exc:

    st.error(
        f"Network/API request failed: {exc}"
    )

except ValueError as exc:

    st.error(
        f"Could not load stock data: {exc}"
    )

except (KeyError, TypeError, IndexError) as exc:

    st.error(
        f"Unexpected API response format: {exc}"
    )

# -------------------------------------------------
# 13. FOOTER
# -------------------------------------------------

st.divider()

st.caption(
    "For learning and demonstration only. "
    "Market data may be delayed, limited, or unavailable. "
    "This dashboard does not provide investment advice."
)
