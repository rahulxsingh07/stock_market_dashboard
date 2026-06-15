"""Stock Market Dashboard - Main Streamlit Application."""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import sys
import time

# Auto-refresh for live data
from streamlit_autorefresh import st_autorefresh

# Set page config FIRST
st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import modules
from data_fetcher import DataFetcher
from technical_indicators import TechnicalIndicators
from charts import ChartBuilder
from database import db

# ==================== AUTO REFRESH ====================
# Refresh every 10 seconds for live market data
st_autorefresh(interval=10000, key="market_refresh")

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    .main { 
        background: linear-gradient(135deg, #0a0e1a 0%, #0f172a 50%, #1a1f3a 100%);
        font-family: 'Inter', sans-serif;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        border-right: 1px solid rgba(0, 180, 216, 0.15);
    }
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        border: 1px solid rgba(0, 180, 216, 0.1);
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        border-color: rgba(0, 180, 216, 0.3);
        box-shadow: 0 8px 30px rgba(0, 180, 216, 0.1);
        transform: translateY(-2px);
    }
    [data-testid="stMetricValue"] {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #00b4d8, #90e0ef);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid rgba(0, 180, 216, 0.2);
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.9));
        color: #f1f5f9;
        padding: 8px 20px;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 180, 216, 0.25);
        border-color: rgba(0, 180, 216, 0.5);
        background: linear-gradient(145deg, rgba(0, 180, 216, 0.15), rgba(30, 41, 59, 0.9));
    }
    .stButton > button:active {
        transform: translateY(0);
    }

    /* Primary button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00b4d8, #0077b6);
        border: none;
        color: white;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #00d4f0, #0088cc);
        box-shadow: 0 8px 25px rgba(0, 180, 216, 0.4);
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        color: #f1f5f9;
        border: 1px solid rgba(0, 180, 216, 0.15);
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    .stTextInput > div > div > input:focus {
        border-color: rgba(0, 180, 216, 0.5);
        box-shadow: 0 0 20px rgba(0, 180, 216, 0.1);
    }

    .stNumberInput > div > div > input {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        color: #f1f5f9;
        border: 1px solid rgba(0, 180, 216, 0.15);
        border-radius: 12px;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        color: #f1f5f9;
        border: 1px solid rgba(0, 180, 216, 0.15);
        border-radius: 12px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(30, 41, 59, 0.5);
        padding: 8px;
        border-radius: 16px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 0.9rem;
        border: 1px solid transparent;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(0, 180, 216, 0.1);
        border-color: rgba(0, 180, 216, 0.2);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00b4d8, #0077b6) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(0, 180, 216, 0.3);
    }

    /* Dataframes */
    .stDataFrame {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(0, 180, 216, 0.1);
    }

    /* Headers */
    h1, h2, h3 {
        color: #f1f5f9 !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
    }
    h1 {
        background: linear-gradient(90deg, #00b4d8, #90e0ef, #00b4d8);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: shimmer 3s linear infinite;
    }
    @keyframes shimmer {
        to { background-position: 200% center; }
    }

    /* Divider */
    hr {
        border-color: rgba(51, 65, 85, 0.5) !important;
        margin: 2rem 0 !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #0a0e1a; }
    ::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #475569; }

    /* Signal badge */
    .signal-badge {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 24px;
        font-size: 0.9rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .signal-bullish {
        background: linear-gradient(135deg, rgba(46, 204, 113, 0.2), rgba(46, 204, 113, 0.1));
        color: #2ecc71;
        border: 1px solid rgba(46, 204, 113, 0.4);
    }
    .signal-bearish {
        background: linear-gradient(135deg, rgba(231, 76, 60, 0.2), rgba(231, 76, 60, 0.1));
        color: #e74c3c;
        border: 1px solid rgba(231, 76, 60, 0.4);
    }
    .signal-neutral {
        background: linear-gradient(135deg, rgba(148, 163, 184, 0.2), rgba(148, 163, 184, 0.1));
        color: #94a3b8;
        border: 1px solid rgba(148, 163, 184, 0.4);
    }

    /* Live indicator */
    .live-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 14px;
        background: linear-gradient(135deg, rgba(46, 204, 113, 0.15), rgba(46, 204, 113, 0.05));
        border: 1px solid rgba(46, 204, 113, 0.3);
        border-radius: 24px;
        font-size: 0.85rem;
        font-weight: 600;
        color: #2ecc71;
    }
    .live-dot {
        width: 8px;
        height: 8px;
        background: #2ecc71;
        border-radius: 50%;
        animation: pulse 2s ease-in-out infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.5; transform: scale(1.2); }
    }

    /* Card containers */
    .glass-card {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8));
        border: 1px solid rgba(0, 180, 216, 0.1);
        border-radius: 20px;
        padding: 24px;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8)) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(0, 180, 216, 0.1) !important;
    }

    /* Success/Error messages */
    .stSuccess {
        background: linear-gradient(135deg, rgba(46, 204, 113, 0.1), rgba(46, 204, 113, 0.05)) !important;
        border: 1px solid rgba(46, 204, 113, 0.3) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px);
    }
    .stError {
        background: linear-gradient(135deg, rgba(231, 76, 60, 0.1), rgba(231, 76, 60, 0.05)) !important;
        border: 1px solid rgba(231, 76, 60, 0.3) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px);
    }
    .stWarning {
        background: linear-gradient(135deg, rgba(243, 156, 18, 0.1), rgba(243, 156, 18, 0.05)) !important;
        border: 1px solid rgba(243, 156, 18, 0.3) !important;
        border-radius: 12px !important;
    }
    .stInfo {
        background: linear-gradient(135deg, rgba(0, 180, 216, 0.1), rgba(0, 180, 216, 0.05)) !important;
        border: 1px solid rgba(0, 180, 216, 0.3) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# ==================== SESSION STATE ====================
if "selected_ticker" not in st.session_state:
    st.session_state.selected_ticker = "AAPL"
if "comparison_tickers" not in st.session_state:
    st.session_state.comparison_tickers = ["AAPL", "GOOGL", "MSFT"]
if "chart_period" not in st.session_state:
    st.session_state.chart_period = "1Y"
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = datetime.now()

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 10px 0 20px 0;">
        <div style="font-size: 2.5rem; margin-bottom: 8px;">📈</div>
        <div style="font-size: 1.4rem; font-weight: 800; background: linear-gradient(90deg, #00b4d8, #90e0ef); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">StockDash</div>
        <div style="font-size: 0.8rem; color: #64748b; margin-top: 4px;">Real-Time Market Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Navigation
    st.markdown("<div style='font-size: 0.85rem; font-weight: 700; color: #94a3b8; margin-bottom: 12px;'>NAVIGATION</div>", unsafe_allow_html=True)

    pages = {
        "Dashboard": "🏠",
        "Stock Analysis": "📊",
        "Stock Comparison": "📉",
        "Watchlist": "⭐",
        "Portfolio": "💼",
        "Top Movers": "🚀"
    }

    for page, icon in pages.items():
        is_active = st.session_state.active_page == page
        btn_type = "primary" if is_active else "secondary"
        if st.button(f"{icon} {page}", key=f"nav_{page}", use_container_width=True, type=btn_type):
            st.session_state.active_page = page
            st.rerun()

    st.markdown("---")

    # Quick Search
    st.markdown("<div style='font-size: 0.85rem; font-weight: 700; color: #94a3b8; margin-bottom: 12px;'>QUICK SEARCH</div>", unsafe_allow_html=True)
    search_ticker = st.text_input("Enter Ticker", value=st.session_state.selected_ticker,
                                   placeholder="e.g., AAPL", key="sidebar_search", 
                                   label_visibility="collapsed")
    if search_ticker:
        st.session_state.selected_ticker = search_ticker.upper().strip()

    st.markdown("---")

    # Live status
    st.markdown(f"""
    <div style="text-align: center; padding: 10px;">
        <div class="live-indicator">
            <div class="live-dot"></div>
            <span>Live Market Data</span>
        </div>
        <div style="font-size: 0.7rem; color: #475569; margin-top: 8px;">
            Last refresh: {datetime.now().strftime('%H:%M:%S')}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='text-align: center; color: #475569; font-size: 0.75rem; padding-top: 20px;'>"
                "Built with Streamlit | Data by Yahoo Finance</div>", 
                unsafe_allow_html=True)

# ==================== HELPER FUNCTIONS ====================

def format_number(num: float, prefix: str = "") -> str:
    """Format large numbers with K, M, B, T suffixes."""
    if num == 0 or num is None or (isinstance(num, float) and np.isnan(num)):
        return "N/A"
    abs_num = abs(num)
    if abs_num >= 1e12:
        return f"{prefix}{num/1e12:.2f}T"
    elif abs_num >= 1e9:
        return f"{prefix}{num/1e9:.2f}B"
    elif abs_num >= 1e6:
        return f"{prefix}{num/1e6:.2f}M"
    elif abs_num >= 1e3:
        return f"{prefix}{num/1e3:.2f}K"
    else:
        return f"{prefix}{num:.2f}"


def render_company_info(ticker: str):
    """Render company information section with glass card styling."""
    info = DataFetcher.get_ticker_info(ticker)

    if info.get("error"):
        st.error(info["error"])
        return

    st.markdown(f"""
    <div class="glass-card" style="margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 20px;">
            <div style="flex: 1; min-width: 300px;">
                <div style="font-size: 0.85rem; color: #00b4d8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 8px;">
                    {info['exchange']} | {info['market']}
                </div>
                <h2 style="margin: 0; font-size: 1.8rem; font-weight: 800;">{info['name']}</h2>
                <div style="font-size: 1.2rem; color: #64748b; font-weight: 600; margin-top: 4px;">{ticker}</div>
                <div style="margin-top: 12px; display: flex; gap: 12px; flex-wrap: wrap;">
                    <span style="background: rgba(0, 180, 216, 0.1); color: #00b4d8; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; border: 1px solid rgba(0, 180, 216, 0.2);">{info['sector']}</span>
                    <span style="background: rgba(155, 89, 182, 0.1); color: #9b59b6; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; border: 1px solid rgba(155, 89, 182, 0.2);">{info['industry']}</span>
                    <span style="background: rgba(243, 156, 18, 0.1); color: #f39c12; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; border: 1px solid rgba(243, 156, 18, 0.2);">📍 {info['country']}</span>
                </div>
            </div>
            <div style="display: flex; gap: 16px; flex-wrap: wrap;">
                <div style="text-align: center; padding: 12px 20px; background: rgba(0,0,0,0.2); border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="font-size: 0.75rem; color: #64748b; margin-bottom: 4px;">EMPLOYEES</div>
                    <div style="font-size: 1.1rem; font-weight: 700; color: #f1f5f9;">{info['employees']:,}</div>
                </div>
                <div style="text-align: center; padding: 12px 20px; background: rgba(0,0,0,0.2); border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);">
                    <div style="font-size: 0.75rem; color: #64748b; margin-bottom: 4px;">CURRENCY</div>
                    <div style="font-size: 1.1rem; font-weight: 700; color: #f1f5f9;">{info['currency']}</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("📋 Company Description"):
        st.markdown(f"<div style='line-height: 1.7; color: #94a3b8;'>{info['description']}</div>", unsafe_allow_html=True)


def render_live_metrics(ticker: str):
    """Render live market data metrics with enhanced styling."""
    data = DataFetcher.get_live_data(ticker)

    if data.get("error"):
        st.error(data["error"])
        return None

    delta_color = "normal" if data["change"] >= 0 else "inverse"

    # Main price display
    st.markdown(f"""
    <div style="display: flex; align-items: baseline; gap: 16px; margin-bottom: 20px; flex-wrap: wrap;">
        <div style="font-size: 3rem; font-weight: 800; background: linear-gradient(90deg, #00b4d8, #90e0ef); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            ${data['current_price']:.2f}
        </div>
        <div style="font-size: 1.2rem; font-weight: 700; color: {'#2ecc71' if data['change'] >= 0 else '#e74c3c'};">
            {data['change']:+.2f} ({data['change_percent']:+.2f}%)
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Metrics grid
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Previous Close", f"${data['previous_close']:.2f}" if data['previous_close'] else "N/A")
    with col2:
        st.metric("Open", f"${data['open']:.2f}" if data['open'] else "N/A")
    with col3:
        st.metric("Day High", f"${data['day_high']:.2f}" if data['day_high'] else "N/A")
    with col4:
        st.metric("Day Low", f"${data['day_low']:.2f}" if data['day_low'] else "N/A")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Volume", format_number(data['volume']))
    with col2:
        st.metric("Market Cap", format_number(data['market_cap'], "$"))
    with col3:
        st.metric("52W High", f"${data['week_52_high']:.2f}" if data['week_52_high'] else "N/A")
    with col4:
        st.metric("52W Low", f"${data['week_52_low']:.2f}" if data['week_52_low'] else "N/A")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("P/E Ratio", f"{data['pe_ratio']:.2f}" if data['pe_ratio'] else "N/A")
    with col2:
        st.metric("EPS", f"${data['eps']:.2f}" if data['eps'] else "N/A")
    with col3:
        div_yield = data['dividend_yield']
        st.metric("Div Yield", f"{div_yield*100:.2f}%" if div_yield else "N/A")
    with col4:
        st.metric("Beta", f"{data['beta']:.2f}" if data['beta'] else "N/A")

    return data


def render_charts_section(ticker: str):
    """Render interactive charts section with improved candlestick spacing."""
    st.markdown("---")
    st.markdown("### 📊 Interactive Charts")

    periods = ["1D", "5D", "1M", "3M", "6M", "1Y", "5Y"]
    cols = st.columns(len(periods))

    for idx, period in enumerate(periods):
        with cols[idx]:
            if st.button(period, key=f"period_{period}", 
                        type="primary" if st.session_state.chart_period == period else "secondary",
                        use_container_width=True):
                st.session_state.chart_period = period
                st.rerun()

    df = DataFetcher.get_historical_data(ticker, st.session_state.chart_period)

    if df.empty:
        st.warning("No historical data available for this period.")
        return

    df = TechnicalIndicators.calculate_all(df)

    fig = ChartBuilder.create_candlestick_chart(df, ticker, st.session_state.chart_period)
    st.plotly_chart(fig, use_container_width=True, key="main_chart")

    st.markdown("### MACD")
    macd_fig = ChartBuilder.create_macd_chart(df, ticker)
    st.plotly_chart(macd_fig, use_container_width=True, key="macd_chart")

    signals = TechnicalIndicators.get_signal_summary(df)

    st.markdown("---")
    st.markdown("### 🎯 Technical Signal Summary")

    sig_class = "signal-bullish" if signals["overall"] == "BULLISH" else                 "signal-bearish" if signals["overall"] == "BEARISH" else "signal-neutral"

    st.markdown(f"""
    <div style="margin-bottom: 24px;">
        <span class="signal-badge {sig_class}">{signals["overall"]}</span>
    </div>
    """, unsafe_allow_html=True)

    sig_cols = st.columns(len(signals["signals"]))
    for idx, (indicator, signal, color) in enumerate(signals["signals"]):
        with sig_cols[idx]:
            st.markdown(f"""
            <div style="text-align: center; padding: 16px; background: linear-gradient(145deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8)); 
                        border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); backdrop-filter: blur(10px);
                        box-shadow: 0 4px 20px rgba(0,0,0,0.2);">
                <div style="font-size: 0.8rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 8px;">{indicator}</div>
                <div style="font-size: 1.1rem; font-weight: 700; color: {color};">{signal}</div>
            </div>
            """, unsafe_allow_html=True)

# ==================== PAGE RENDERS ====================

def render_dashboard():
    """Render main dashboard page."""
    st.markdown("# 🏠 Dashboard")
    st.markdown("<div style='color: #64748b; font-size: 1rem; margin-bottom: 24px;'>Welcome to your real-time stock market command center.</div>", unsafe_allow_html=True)

    ticker = st.session_state.selected_ticker

    render_company_info(ticker)

    st.markdown("---")
    st.markdown("### 💹 Live Market Data")

    live_data = render_live_metrics(ticker)

    if live_data:
        col1, col2 = st.columns(2)
        with col1:
            if not db.is_in_watchlist(ticker):
                if st.button(f"⭐ Add {ticker} to Watchlist", use_container_width=True):
                    success, msg = db.add_to_watchlist(ticker)
                    if success:
                        st.success(msg)
                    else:
                        st.warning(msg)
            else:
                st.info(f"{ticker} is already in your watchlist")

        with col2:
            if st.button(f"💼 Add {ticker} to Portfolio", use_container_width=True):
                st.session_state.active_page = "Portfolio"
                st.rerun()

    render_charts_section(ticker)


def render_stock_analysis():
    """Render detailed stock analysis page."""
    st.markdown("# 📊 Stock Analysis")

    ticker = st.text_input("Enter Stock Ticker", value=st.session_state.selected_ticker, 
                            key="analysis_ticker").upper().strip()

    if ticker:
        st.session_state.selected_ticker = ticker

        render_company_info(ticker)
        st.markdown("---")
        render_live_metrics(ticker)
        render_charts_section(ticker)

        st.markdown("---")
        st.markdown("### 📋 Historical Data")

        df = DataFetcher.get_historical_data(ticker, st.session_state.chart_period)
        if not df.empty:
            df = TechnicalIndicators.calculate_all(df)

            display_df = df[["Date", "Open", "High", "Low", "Close", "Volume", 
                            "SMA_20", "SMA_50", "RSI"]].copy()
            display_df["Date"] = pd.to_datetime(display_df["Date"]).dt.strftime("%Y-%m-%d")

            for col in ["Open", "High", "Low", "Close", "SMA_20", "SMA_50"]:
                display_df[col] = display_df[col].round(2)
            display_df["RSI"] = display_df["RSI"].round(2)
            display_df["Volume"] = display_df["Volume"].apply(lambda x: f"{int(x):,}")

            st.dataframe(display_df, use_container_width=True, hide_index=True, height=400)


def render_stock_comparison():
    """Render stock comparison page."""
    st.markdown("# 📉 Stock Comparison")
    st.markdown("<div style='color: #64748b; font-size: 1rem; margin-bottom: 24px;'>Compare performance of up to 5 stocks side by side.</div>", unsafe_allow_html=True)

    st.markdown("### Select Stocks to Compare")

    cols = st.columns(5)
    tickers = []

    for i in range(5):
        with cols[i]:
            default = st.session_state.comparison_tickers[i] if i < len(st.session_state.comparison_tickers) else ""
            t = st.text_input(f"Stock {i+1}", value=default, key=f"compare_{i}").upper().strip()
            if t:
                tickers.append(t)

    st.session_state.comparison_tickers = tickers

    if len(tickers) < 2:
        st.warning("Please enter at least 2 tickers to compare.")
        return

    period = st.selectbox("Time Period", ["1M", "3M", "6M", "1Y", "5Y"], 
                          index=3, key="compare_period")

    data_dict = DataFetcher.get_multiple_tickers_data(tickers, period)

    if not data_dict:
        st.error("Failed to fetch data for comparison. Please check the tickers.")
        return

    st.markdown("---")
    fig = ChartBuilder.create_comparison_chart(data_dict, period)
    st.plotly_chart(fig, use_container_width=True, key="comparison_chart")

    st.markdown("---")
    st.markdown("### 📊 Performance Summary")

    summary_data = []
    for ticker, df in data_dict.items():
        if not df.empty and len(df) > 1:
            start_price = df["Close"].iloc[0]
            end_price = df["Close"].iloc[-1]
            change = ((end_price / start_price) - 1) * 100
            high = df["High"].max()
            low = df["Low"].min()
            avg_volume = df["Volume"].mean()

            summary_data.append({
                "Ticker": ticker,
                "Start Price": f"${start_price:.2f}",
                "End Price": f"${end_price:.2f}",
                "Change %": f"{change:+.2f}%",
                "Period High": f"${high:.2f}",
                "Period Low": f"${low:.2f}",
                "Avg Volume": f"{int(avg_volume):,}"
            })

    if summary_data:
        summary_df = pd.DataFrame(summary_data)
        st.dataframe(summary_df, use_container_width=True, hide_index=True)


def render_watchlist():
    """Render watchlist page."""
    st.markdown("# ⭐ Watchlist")
    st.markdown("<div style='color: #64748b; font-size: 1rem; margin-bottom: 24px;'>Track your favorite stocks in one place.</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])
    with col1:
        new_ticker = st.text_input("Add Stock to Watchlist", placeholder="e.g., TSLA", 
                                   key="watchlist_add")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Add", use_container_width=True, key="add_watchlist_btn"):
            if new_ticker:
                success, msg = db.add_to_watchlist(new_ticker)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)

    st.markdown("---")

    watchlist = db.get_watchlist()

    if not watchlist:
        st.info("Your watchlist is empty. Add some stocks to get started!")
        return

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("📥 Export Watchlist to CSV", use_container_width=True):
            export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "watchlist_export.csv")
            success, msg = db.export_watchlist_to_csv(export_path)
            if success:
                with open(export_path, "rb") as f:
                    st.download_button(
                        label="Download CSV",
                        data=f,
                        file_name="watchlist.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            else:
                st.error(msg)

    with col2:
        if st.button("🗑️ Clear Watchlist", use_container_width=True):
            for t in watchlist[:]:
                db.remove_from_watchlist(t)
            st.success("Watchlist cleared!")
            st.rerun()

    st.markdown("---")
    st.markdown("### Your Watchlist")

    for ticker in watchlist:
        data = DataFetcher.get_live_data(ticker)
        info = DataFetcher.get_ticker_info(ticker)

        with st.container():
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1])

            with col1:
                name = info.get("name", ticker)
                st.markdown(f"**{ticker}**")
                st.markdown(f"<span style='color: #64748b; font-size: 0.85rem;'>{name}</span>", 
                           unsafe_allow_html=True)

            with col2:
                if not data.get("error"):
                    price = data.get("current_price", 0)
                    st.markdown(f"<span style='font-size: 1.2rem; font-weight: 700;'>${price:.2f}</span>", 
                               unsafe_allow_html=True)
                else:
                    st.markdown("N/A")

            with col3:
                if not data.get("error"):
                    change = data.get("change_percent", 0)
                    color = "#2ecc71" if change >= 0 else "#e74c3c"
                    st.markdown(f"<span style='color: {color}; font-weight: 600;'>{change:+.2f}%</span>", 
                               unsafe_allow_html=True)

            with col4:
                if not data.get("error"):
                    vol = data.get("volume", 0)
                    st.markdown(f"<span style='color: #64748b;'>Vol: {format_number(vol)}</span>", 
                               unsafe_allow_html=True)

            with col5:
                if st.button("🗑️", key=f"remove_wl_{ticker}", help="Remove from watchlist"):
                    db.remove_from_watchlist(ticker)
                    st.rerun()

            st.markdown("<hr style='margin: 8px 0; border-color: #334155;'>", unsafe_allow_html=True)


def render_portfolio():
    """Render portfolio tracker page."""
    st.markdown("# 💼 Portfolio Tracker")
    st.markdown("<div style='color: #64748b; font-size: 1rem; margin-bottom: 24px;'>Track your investments and monitor performance.</div>", unsafe_allow_html=True)

    st.markdown("### Add Holding")

    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

    with col1:
        ticker = st.text_input("Ticker", placeholder="e.g., AAPL", key="portfolio_ticker").upper().strip()
    with col2:
        quantity = st.number_input("Quantity", min_value=0.0, step=1.0, value=0.0, key="portfolio_qty")
    with col3:
        avg_price = st.number_input("Avg Buy Price ($)", min_value=0.0, step=0.01, value=0.0, key="portfolio_price")
    with col4:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Add", use_container_width=True, key="add_portfolio_btn"):
            if ticker and quantity > 0 and avg_price > 0:
                success, msg = db.add_to_portfolio(ticker, quantity, avg_price)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.warning("Please fill in all fields with valid values.")

    st.markdown("---")

    portfolio = db.get_portfolio()

    if not portfolio:
        st.info("Your portfolio is empty. Add some holdings to get started!")
        return

    if st.button("📥 Export Portfolio to CSV", use_container_width=True):
        export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio_export.csv")
        success, msg = db.export_portfolio_to_csv(export_path)
        if success:
            with open(export_path, "rb") as f:
                st.download_button(
                    label="Download CSV",
                    data=f,
                    file_name="portfolio.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.error(msg)

    st.markdown("---")

    # Calculate portfolio value
    holdings_data = []
    total_invested = 0
    total_current = 0

    for holding in portfolio:
        ticker = holding["ticker"]
        qty = holding["quantity"]
        avg_buy = holding["avg_buy_price"]

        live = DataFetcher.get_live_data(ticker)

        if live.get("error"):
            current_price = 0
        else:
            current_price = live.get("current_price", 0)

        invested = qty * avg_buy
        current_value = qty * current_price
        pnl = current_value - invested
        pnl_percent = ((current_price / avg_buy) - 1) * 100 if avg_buy > 0 else 0

        total_invested += invested
        total_current += current_value

        holdings_data.append({
            "ticker": ticker,
            "quantity": qty,
            "avg_buy": avg_buy,
            "current_price": current_price,
            "invested": invested,
            "current_value": current_value,
            "pnl": pnl,
            "pnl_percent": pnl_percent
        })

    # Portfolio summary
    st.markdown("### 📊 Portfolio Summary")

    total_pnl = total_current - total_invested
    total_pnl_percent = ((total_current / total_invested) - 1) * 100 if total_invested > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Invested", f"${total_invested:,.2f}")
    with col2:
        st.metric("Current Value", f"${total_current:,.2f}")
    with col3:
        st.metric("Total P&L", f"${total_pnl:,.2f}", f"{total_pnl_percent:+.2f}%",
                  delta_color="normal" if total_pnl >= 0 else "inverse")
    with col4:
        st.metric("Holdings", str(len(holdings_data)))

    st.markdown("---")

    # Portfolio allocation chart
    st.markdown("### 🥧 Portfolio Allocation")
    if holdings_data:
        fig = ChartBuilder.create_portfolio_chart(holdings_data)
        st.plotly_chart(fig, use_container_width=True, key="portfolio_chart")

    st.markdown("---")

    # Holdings table
    st.markdown("### 📋 Holdings Detail")

    for holding in holdings_data:
        ticker = holding["ticker"]
        pnl_color = "#2ecc71" if holding["pnl"] >= 0 else "#e74c3c"

        with st.container():
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1])

            with col1:
                st.markdown(f"**{ticker}**")
            with col2:
                st.markdown(f"Qty: {holding['quantity']:.2f}")
            with col3:
                st.markdown(f"Avg Buy: ${holding['avg_buy']:.2f}")
            with col4:
                st.markdown(f"Current: ${holding['current_price']:.2f}")
            with col5:
                st.markdown(f"Value: ${holding['current_value']:,.2f}")
            with col6:
                st.markdown(f"<span style='color: {pnl_color}; font-weight: 700;'>"
                           f"P&L: ${holding['pnl']:,.2f} ({holding['pnl_percent']:+.2f}%)</span>",
                           unsafe_allow_html=True)

            if st.button(f"🗑️ Remove {ticker}", key=f"remove_port_{ticker}"):
                db.remove_from_portfolio(ticker)
                st.rerun()

            st.markdown("<hr style='margin: 8px 0; border-color: #334155;'>", unsafe_allow_html=True)


def render_top_movers():
    """Render top movers page."""
    st.markdown("# 🚀 Top Movers")
    st.markdown("<div style='color: #64748b; font-size: 1rem; margin-bottom: 24px;'>Today's biggest gainers, losers, and most active stocks.</div>", unsafe_allow_html=True)

    with st.spinner("Loading market data..."):
        movers = DataFetcher.get_top_movers()

    if movers.get("error"):
        st.error(f"Error fetching top movers: {movers['error']}")
        return

    tab1, tab2, tab3 = st.tabs(["📈 Top Gainers", "📉 Top Losers", "🔥 Most Active"])

    with tab1:
        st.markdown("### 📈 Top Gainers")
        if movers["gainers"]:
            fig = ChartBuilder.create_top_movers_chart(movers["gainers"], "Top Gainers", "success")
            st.plotly_chart(fig, use_container_width=True, key="gainers_chart")

            gainers_df = pd.DataFrame(movers["gainers"])
            gainers_df["price"] = gainers_df["price"].apply(lambda x: f"${x:.2f}")
            gainers_df["change"] = gainers_df["change"].apply(lambda x: f"${x:+.2f}")
            gainers_df["change_percent"] = gainers_df["change_percent"].apply(lambda x: f"{x:+.2f}%")
            gainers_df["volume"] = gainers_df["volume"].apply(lambda x: format_number(x))
            gainers_df["market_cap"] = gainers_df["market_cap"].apply(lambda x: format_number(x, "$"))
            gainers_df.columns = ["Ticker", "Price", "Change", "Change %", "Volume", "Market Cap"]
            st.dataframe(gainers_df, use_container_width=True, hide_index=True)
        else:
            st.info("No gainers data available.")

    with tab2:
        st.markdown("### 📉 Top Losers")
        if movers["losers"]:
            fig = ChartBuilder.create_top_movers_chart(movers["losers"], "Top Losers", "danger")
            st.plotly_chart(fig, use_container_width=True, key="losers_chart")

            losers_df = pd.DataFrame(movers["losers"])
            losers_df["price"] = losers_df["price"].apply(lambda x: f"${x:.2f}")
            losers_df["change"] = losers_df["change"].apply(lambda x: f"${x:+.2f}")
            losers_df["change_percent"] = losers_df["change_percent"].apply(lambda x: f"{x:+.2f}%")
            losers_df["volume"] = losers_df["volume"].apply(lambda x: format_number(x))
            losers_df["market_cap"] = losers_df["market_cap"].apply(lambda x: format_number(x, "$"))
            losers_df.columns = ["Ticker", "Price", "Change", "Change %", "Volume", "Market Cap"]
            st.dataframe(losers_df, use_container_width=True, hide_index=True)
        else:
            st.info("No losers data available.")

    with tab3:
        st.markdown("### 🔥 Most Active")
        if movers["most_active"]:
            active_sorted = sorted(movers["most_active"], key=lambda x: x["volume"], reverse=True)

            tickers = [d["ticker"] for d in active_sorted]
            volumes = [d["volume"] for d in active_sorted]
            colors = px.colors.qualitative.Bold[:len(tickers)]

            fig = go.Figure(data=[go.Bar(
                x=tickers,
                y=volumes,
                marker_color=colors,
                text=[format_number(v) for v in volumes],
                textposition="outside"
            )])

            fig.update_layout(
                title="Most Active by Volume",
                xaxis_title="Ticker",
                yaxis_title="Volume",
                height=400,
                showlegend=False,
                plot_bgcolor="#0f172a",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#f1f5f9"
            )
            fig.update_xaxes(gridcolor="#334155", linecolor="#334155")
            fig.update_yaxes(gridcolor="#334155", linecolor="#334155")

            st.plotly_chart(fig, use_container_width=True, key="active_chart")

            active_df = pd.DataFrame(movers["most_active"])
            active_df["price"] = active_df["price"].apply(lambda x: f"${x:.2f}")
            active_df["change"] = active_df["change"].apply(lambda x: f"${x:+.2f}")
            active_df["change_percent"] = active_df["change_percent"].apply(lambda x: f"{x:+.2f}%")
            active_df["volume"] = active_df["volume"].apply(lambda x: format_number(x))
            active_df["market_cap"] = active_df["market_cap"].apply(lambda x: format_number(x, "$"))
            active_df.columns = ["Ticker", "Price", "Change", "Change %", "Volume", "Market Cap"]
            st.dataframe(active_df, use_container_width=True, hide_index=True)
        else:
            st.info("No activity data available.")


# ==================== MAIN ROUTER ====================

def main():
    """Main application router."""
    page = st.session_state.active_page

    if page == "Dashboard":
        render_dashboard()
    elif page == "Stock Analysis":
        render_stock_analysis()
    elif page == "Stock Comparison":
        render_stock_comparison()
    elif page == "Watchlist":
        render_watchlist()
    elif page == "Portfolio":
        render_portfolio()
    elif page == "Top Movers":
        render_top_movers()

if __name__ == "__main__":
    main()
