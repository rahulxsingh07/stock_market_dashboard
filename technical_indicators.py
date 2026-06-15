"""Technical Indicators calculation module."""
import pandas as pd
import numpy as np
from typing import Dict, Optional

class TechnicalIndicators:
    """Calculate various technical indicators for stock analysis."""

    @staticmethod
    def sma(data: pd.Series, window: int) -> pd.Series:
        """Simple Moving Average."""
        return data.rolling(window=window, min_periods=1).mean()

    @staticmethod
    def ema(data: pd.Series, window: int) -> pd.Series:
        """Exponential Moving Average."""
        return data.ewm(span=window, adjust=False, min_periods=1).mean()

    @staticmethod
    def rsi(data: pd.Series, window: int = 14) -> pd.Series:
        """Relative Strength Index."""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window, min_periods=1).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window, min_periods=1).mean()

        # Handle division by zero
        rs = gain / loss.replace(0, np.nan)
        rs = rs.fillna(0)

        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def macd(data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
        """MACD (Moving Average Convergence Divergence)."""
        ema_fast = TechnicalIndicators.ema(data, fast)
        ema_slow = TechnicalIndicators.ema(data, slow)
        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.ema(macd_line, signal)
        histogram = macd_line - signal_line

        return {
            "macd": macd_line,
            "signal": signal_line,
            "histogram": histogram
        }

    @staticmethod
    def bollinger_bands(data: pd.Series, window: int = 20, num_std: float = 2.0) -> Dict:
        """Bollinger Bands."""
        sma = TechnicalIndicators.sma(data, window)
        std = data.rolling(window=window, min_periods=1).std()

        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)

        return {
            "upper": upper_band,
            "middle": sma,
            "lower": lower_band,
            "bandwidth": ((upper_band - lower_band) / sma).replace([np.inf, -np.inf], 0).fillna(0),
            "percent_b": ((data - lower_band) / (upper_band - lower_band)).replace([np.inf, -np.inf], 0.5).fillna(0.5)
        }

    @staticmethod
    def calculate_all(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators and add to DataFrame."""
        if df.empty or "Close" not in df.columns:
            return df

        close = df["Close"]

        # SMA
        df["SMA_20"] = TechnicalIndicators.sma(close, 20)
        df["SMA_50"] = TechnicalIndicators.sma(close, 50)

        # EMA
        df["EMA_20"] = TechnicalIndicators.ema(close, 20)

        # RSI
        df["RSI"] = TechnicalIndicators.rsi(close, 14)

        # MACD
        macd_data = TechnicalIndicators.macd(close)
        df["MACD"] = macd_data["macd"]
        df["MACD_Signal"] = macd_data["signal"]
        df["MACD_Histogram"] = macd_data["histogram"]

        # Bollinger Bands
        bb_data = TechnicalIndicators.bollinger_bands(close)
        df["BB_Upper"] = bb_data["upper"]
        df["BB_Middle"] = bb_data["middle"]
        df["BB_Lower"] = bb_data["lower"]

        return df

    @staticmethod
    def get_signal_summary(df: pd.DataFrame) -> Dict:
        """Generate trading signal summary based on indicators."""
        if df.empty or len(df) < 50:
            return {"overall": "NEUTRAL", "signals": []}

        latest = df.iloc[-1]
        signals = []

        # RSI Signal
        rsi_val = latest.get("RSI", 50)
        if rsi_val > 70:
            signals.append(("RSI", "OVERBOUGHT", "red"))
        elif rsi_val < 30:
            signals.append(("RSI", "OVERSOLD", "green"))
        else:
            signals.append(("RSI", "NEUTRAL", "gray"))

        # MACD Signal
        macd_val = latest.get("MACD", 0)
        macd_signal = latest.get("MACD_Signal", 0)
        if macd_val > macd_signal:
            signals.append(("MACD", "BULLISH", "green"))
        else:
            signals.append(("MACD", "BEARISH", "red"))

        # SMA Cross
        sma20 = latest.get("SMA_20", 0)
        sma50 = latest.get("SMA_50", 0)
        if sma20 > sma50:
            signals.append(("SMA", "BULLISH (20 > 50)", "green"))
        else:
            signals.append(("SMA", "BEARISH (20 < 50)", "red"))

        # Price vs Bollinger Bands
        close = latest.get("Close", 0)
        bb_upper = latest.get("BB_Upper", 0)
        bb_lower = latest.get("BB_Lower", 0)
        if close > bb_upper:
            signals.append(("Bollinger", "ABOVE UPPER (Overbought)", "red"))
        elif close < bb_lower:
            signals.append(("Bollinger", "BELOW LOWER (Oversold)", "green"))
        else:
            signals.append(("Bollinger", "WITHIN BANDS", "gray"))

        # Overall signal
        bullish_count = sum(1 for s in signals if s[1] in ["BULLISH", "BULLISH (20 > 50)", "OVERSOLD", "BELOW LOWER (Oversold)"])
        bearish_count = sum(1 for s in signals if s[1] in ["BEARISH", "BEARISH (20 < 50)", "OVERBOUGHT", "ABOVE UPPER (Overbought)"])

        if bullish_count > bearish_count:
            overall = "BULLISH"
        elif bearish_count > bullish_count:
            overall = "BEARISH"
        else:
            overall = "NEUTRAL"

        return {"overall": overall, "signals": signals}
