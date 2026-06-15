"""Data fetching module using yfinance with error handling and caching."""
import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import streamlit as st
from functools import lru_cache
import time

# Cache configuration
CACHE_TTL = 60  # seconds for live data

class DataFetcher:
    """Handles all stock data fetching with robust error handling."""

    @staticmethod
    def _safe_float(value, default=0.0) -> float:
        """Safely convert value to float."""
        try:
            if value is None or pd.isna(value):
                return default
            return float(value)
        except (ValueError, TypeError):
            return default

    @staticmethod
    def _safe_int(value, default=0) -> int:
        """Safely convert value to int."""
        try:
            if value is None or pd.isna(value):
                return default
            return int(value)
        except (ValueError, TypeError):
            return default

    @staticmethod
    @st.cache_data(ttl=CACHE_TTL)
    def get_ticker_info(ticker: str) -> Dict:
        """Fetch comprehensive ticker info with error handling."""
        try:
            ticker = ticker.upper().strip()
            stock = yf.Ticker(ticker)
            info = stock.info

            if not info or len(info) < 5:
                return {"error": f"No data found for {ticker}. Please check the ticker symbol."}

            return {
                "ticker": ticker,
                "name": info.get("longName", info.get("shortName", ticker)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "country": info.get("country", "N/A"),
                "website": info.get("website", ""),
                "description": info.get("longBusinessSummary", "No description available."),
                "employees": DataFetcher._safe_int(info.get("fullTimeEmployees")),
                "currency": info.get("currency", "USD"),
                "exchange": info.get("exchange", "N/A"),
                "market": info.get("market", "N/A"),
                "error": None
            }
        except Exception as e:
            return {"error": f"Failed to fetch info for {ticker}: {str(e)}"}

    @staticmethod
    @st.cache_data(ttl=CACHE_TTL)
    def get_live_data(ticker: str) -> Dict:
        """Fetch live market data with error handling."""
        try:
            ticker = ticker.upper().strip()
            stock = yf.Ticker(ticker)

            # Get current session data
            hist = stock.history(period="1d", interval="1m")
            info = stock.info

            if hist.empty and not info:
                return {"error": f"No live data available for {ticker}."}

            current_price = DataFetcher._safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
            prev_close = DataFetcher._safe_float(info.get("previousClose") or info.get("regularMarketPreviousClose"))

            if current_price == 0 and not hist.empty:
                current_price = DataFetcher._safe_float(hist["Close"].iloc[-1])

            if prev_close == 0:
                prev_close = DataFetcher._safe_float(info.get("regularMarketPreviousClose"))

            day_high = DataFetcher._safe_float(info.get("dayHigh") or info.get("regularMarketDayHigh"))
            day_low = DataFetcher._safe_float(info.get("dayLow") or info.get("regularMarketDayLow"))
            open_price = DataFetcher._safe_float(info.get("open") or info.get("regularMarketOpen"))
            volume = DataFetcher._safe_int(info.get("volume") or info.get("regularMarketVolume"))
            market_cap = DataFetcher._safe_int(info.get("marketCap"))

            # Calculate change
            change = current_price - prev_close if current_price and prev_close else 0
            change_percent = (change / prev_close * 100) if prev_close else 0

            # 52 week range
            week_52_high = DataFetcher._safe_float(info.get("fiftyTwoWeekHigh"))
            week_52_low = DataFetcher._safe_float(info.get("fiftyTwoWeekLow"))

            # Additional metrics
            pe_ratio = DataFetcher._safe_float(info.get("trailingPE"))
            eps = DataFetcher._safe_float(info.get("trailingEps"))
            dividend_yield = DataFetcher._safe_float(info.get("dividendYield"))
            if dividend_yield > 1:
                dividend_yield = dividend_yield / 100

            beta = DataFetcher._safe_float(info.get("beta"))

            return {
                "ticker": ticker,
                "current_price": current_price,
                "previous_close": prev_close,
                "open": open_price,
                "day_high": day_high,
                "day_low": day_low,
                "volume": volume,
                "market_cap": market_cap,
                "change": change,
                "change_percent": change_percent,
                "week_52_high": week_52_high,
                "week_52_low": week_52_low,
                "pe_ratio": pe_ratio,
                "eps": eps,
                "dividend_yield": dividend_yield,
                "beta": beta,
                "error": None
            }
        except Exception as e:
            return {"error": f"Failed to fetch live data for {ticker}: {str(e)}"}

    @staticmethod
    @st.cache_data(ttl=300)
    def get_historical_data(ticker: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
        """Fetch historical price data."""
        try:
            ticker = ticker.upper().strip()
            stock = yf.Ticker(ticker)

            # Map UI periods to yfinance periods
            period_map = {
                "1D": ("1d", "1m"),
                "5D": ("5d", "5m"),
                "1M": ("1mo", "30m"),
                "3M": ("3mo", "1d"),
                "6M": ("6mo", "1d"),
                "1Y": ("1y", "1d"),
                "5Y": ("5y", "1wk"),
            }

            yf_period, yf_interval = period_map.get(period, ("1y", "1d"))

            df = stock.history(period=yf_period, interval=yf_interval)

            if df.empty:
                return pd.DataFrame()

            df = df.reset_index()
            if "Datetime" in df.columns:
                df = df.rename(columns={"Datetime": "Date"})
            elif "Date" not in df.columns:
                df.index.name = "Date"
                df = df.reset_index()

            return df
        except Exception as e:
            st.error(f"Error fetching historical data for {ticker}: {str(e)}")
            return pd.DataFrame()

    @staticmethod
    @st.cache_data(ttl=300)
    def get_multiple_tickers_data(tickers: List[str], period: str = "1y") -> Dict[str, pd.DataFrame]:
        """Fetch data for multiple tickers for comparison."""
        result = {}
        for ticker in tickers:
            df = DataFetcher.get_historical_data(ticker, period)
            if not df.empty:
                result[ticker] = df
        return result

    @staticmethod
    @st.cache_data(ttl=600)
    def get_top_movers() -> Dict[str, List[Dict]]:
        """Fetch top gainers, losers, and most active stocks."""
        try:
            # Use major indices as proxy for top movers
            # yfinance does not have a direct top movers API, so we use a curated list
            major_tickers = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
                "AMD", "INTC", "CRM", "ADBE", "PYPL", "UBER", "COIN", "PLTR",
                "BA", "JPM", "V", "WMT", "DIS", "NKE", "PFE", "JNJ",
                "BAC", "XOM", "CVX", "COP", "MRK", "LLY", "UNH", "ABBV"
            ]

            data = []
            for ticker in major_tickers:
                try:
                    info = DataFetcher.get_live_data(ticker)
                    if not info.get("error") and info.get("current_price", 0) > 0:
                        data.append({
                            "ticker": ticker,
                            "price": info["current_price"],
                            "change": info["change"],
                            "change_percent": info["change_percent"],
                            "volume": info["volume"],
                            "market_cap": info["market_cap"]
                        })
                except Exception:
                    continue

            # Sort by different criteria
            gainers = sorted([d for d in data if d["change_percent"] > 0], 
                           key=lambda x: x["change_percent"], reverse=True)[:10]
            losers = sorted([d for d in data if d["change_percent"] < 0], 
                          key=lambda x: x["change_percent"])[:10]
            most_active = sorted(data, key=lambda x: x["volume"], reverse=True)[:10]

            return {
                "gainers": gainers,
                "losers": losers,
                "most_active": most_active,
                "error": None
            }
        except Exception as e:
            return {"error": str(e), "gainers": [], "losers": [], "most_active": []}
