import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Set page configuration
st.set_page_config(page_title="Stock Market Viewer", page_icon="📈", layout="wide")

# Custom CSS for styling
st.markdown("""
<style>
    .metric-container {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .metric-title {
        font-size: 1.1rem;
        color: #555;
        margin-bottom: 5px;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📈 Stock Market Data Viewer")
st.markdown("A simple web application to view and analyze stock market data.")

# Sidebar for inputs
st.sidebar.header("User Input")
stock_symbol = st.sidebar.text_input("Enter Stock Symbol (e.g., AAPL, TSLA, GOOG)", "AAPL").upper()
time_period = st.sidebar.radio("Select Time Period", ("7 Days", "1 Month", "3 Months", "1 Year"))

# Period mapping for yfinance
period_map = {
    "7 Days": "7d",
    "1 Month": "1mo",
    "3 Months": "3mo",
    "1 Year": "1y"
}
selected_period = period_map[time_period]

@st.cache_data(ttl=300)
def load_data(symbol, period):
    """Fetch stock data from yfinance."""
    stock = yf.Ticker(symbol)
    hist = stock.history(period=period)
    info = stock.info
    return hist, info

if stock_symbol:
    with st.spinner(f"Fetching data for {stock_symbol}..."):
        try:
            hist, info = load_data(stock_symbol, selected_period)
            
            if hist.empty:
                st.error(f"Could not fetch data for symbol '{stock_symbol}'. Please check if the symbol is valid.")
            else:
                # Get current data
                stock_name = info.get('shortName', stock_symbol)
                current_price = hist['Close'].iloc[-1]
                previous_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                price_change = current_price - previous_price
                percent_change = (price_change / previous_price) * 100
                
                # Display Header Metrics
                st.subheader(f"{stock_name} ({stock_symbol})")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(label="Current Price", value=f"${current_price:.2f}", delta=f"{price_change:.2f} ({percent_change:.2f}%)")
                    
                with col2:
                    st.metric(label="High (Period)", value=f"${hist['High'].max():.2f}")
                    
                with col3:
                    st.metric(label="Low (Period)", value=f"${hist['Low'].min():.2f}")
                    
                # Charting with Plotly
                st.markdown("---")
                st.subheader(f"Price Trend ({time_period})")
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=hist.index, y=hist['Close'], mode='lines', name='Close Price', line=dict(color='#1f77b4', width=2)))
                
                fig.update_layout(
                    title=f"{stock_symbol} Closing Price Over Time",
                    xaxis_title="Date",
                    yaxis_title="Price (USD)",
                    hovermode="x unified",
                    template="plotly_white",
                    margin=dict(l=20, r=20, t=40, b=20)
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Raw Data Expander
                with st.expander("View Raw Historical Data"):
                    # Format index to show just the date
                    display_hist = hist.copy()
                    display_hist.index = display_hist.index.strftime('%Y-%m-%d')
                    st.dataframe(display_hist[['Open', 'High', 'Low', 'Close', 'Volume']].tail(10))

        except Exception as e:
            st.error(f"An error occurred while fetching data: {e}. Please make sure the stock symbol is correct.")
else:
    st.info("Please enter a stock symbol in the sidebar to view data.")
