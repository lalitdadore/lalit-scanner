import streamlit as st
import yfinance as yf
import pandas_ta as ta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time

st.set_page_config(page_title="AI Terminal Fix", layout="wide")

# --- FIXED FEATURES (As requested) ---
st.sidebar.title("🕹️ System Control")
# Multi-Timeframe Button
tf = st.sidebar.selectbox("Multi-Timeframe Selection:", ["1h", "1d", "15m", "5m", "1m"], index=0)
# Auto-Refresh Button
auto_refresh = st.sidebar.toggle("Auto-Refresh Mode (10s)", value=True)

market = st.sidebar.radio("Market Choice:", ["Crypto (Live)", "NSE Stocks", "Index"])

if market == "NSE Stocks":
    tickers = ["RELIANCE.NS", "SBIN.NS", "TATAMOTORS.NS"]
elif market == "Crypto (Live)":
    tickers = ["BTC-USD", "ETH-USD", "SOL-USD"]
else:
    tickers = ["^NSEI", "^NSEBANK"]

st.title(f"🚀 AI Scanner: {market} ({tf})")

container = st.empty()

while True:
    with container.container():
        st.caption(f"Last Sync: {time.strftime('%H:%M:%S')}")
        
        for t in tickers:
            try:
                # Optimized fetching: Agar 15m se niche hai toh period chota rakhein
                d_period = "4d" if "m" in tf else "10d"
                
                # Data download with a direct fix for 'fetch' issue
                data = yf.Ticker(t)
                df = data.history(period=d_period, interval=tf)
                
                if not df.empty and len(df) > 20:
                    # INDICATORS
                    df['EMA200'] = ta.ema(df['Close'], length=200)
                    df['RSI'] = ta.rsi(df['Close'], length=14)
                    
                    # Resistance Breakout Logic
                    res = df['High'].rolling(window=20).max().iloc[-2]
                    last_c = df['Close'].iloc[-1]
                    rsi_v = df['RSI'].iloc[-1]
                    ema_v = df['EMA200'].iloc[-1] if not df['EMA200'].isnull().all() else None

                    # CHART
                    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.7, 0.3])
                    fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name='Price'), row=1, col=1)
                    
                    if ema_v:
                        fig.add_trace(go.Scatter(x=df.index, y=df['EMA200'], line=dict(color='white', width=2), name='200 EMA'), row=1, col=1)
                    
                    fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], line=dict(color='orange'), name='RSI'), row=2, col=1)

                    # SIGNAL
                    if ema_v and last_c > ema_v and last_c > res and rsi_v > 50:
                        st.success(f"🎯 **BUY SIGNAL**: {t} Breakout!")
                    else:
                        st.info(f"⚪ {t}: Analyzing... (Price: {last_c:.2f})")

                    fig.update_layout(height=500, template="plotly_dark", xaxis_rangeslider_visible=False)
                    st.plotly_chart(fig, use_container_width=True)
                    st.markdown("---")
                else:
                    st.warning(f"⚠️ {t}: Data fetch nahi ho raha. Kripya Timeframe badalkar '1h' karein.")
            except:
                continue
                
    if not auto_refresh:
        break
    time.sleep(10)
    st.rerun()