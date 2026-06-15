"""SQLite Database Manager for Watchlist and Portfolio."""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_dashboard.db")

class DatabaseManager:
    """Handles all SQLite operations for watchlist and portfolio."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Initialize database tables."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Watchlist table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS watchlist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticker TEXT NOT NULL UNIQUE,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Portfolio table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS portfolio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticker TEXT NOT NULL UNIQUE,
                    quantity REAL NOT NULL,
                    avg_buy_price REAL NOT NULL,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.commit()

    # ==================== WATCHLIST METHODS ====================

    def add_to_watchlist(self, ticker: str) -> Tuple[bool, str]:
        """Add a stock to the watchlist."""
        ticker = ticker.upper().strip()
        if not ticker:
            return False, "Ticker cannot be empty."

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO watchlist (ticker) VALUES (?)",
                    (ticker,)
                )
                conn.commit()
                return True, f"{ticker} added to watchlist."
        except sqlite3.IntegrityError:
            return False, f"{ticker} is already in watchlist."
        except Exception as e:
            return False, f"Error adding {ticker}: {str(e)}"

    def remove_from_watchlist(self, ticker: str) -> Tuple[bool, str]:
        """Remove a stock from the watchlist."""
        ticker = ticker.upper().strip()
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM watchlist WHERE ticker = ?", (ticker,))
                conn.commit()
                if cursor.rowcount > 0:
                    return True, f"{ticker} removed from watchlist."
                return False, f"{ticker} not found in watchlist."
        except Exception as e:
            return False, f"Error removing {ticker}: {str(e)}"

    def get_watchlist(self) -> List[str]:
        """Get all tickers in watchlist."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT ticker FROM watchlist ORDER BY added_at DESC")
                return [row["ticker"] for row in cursor.fetchall()]
        except Exception:
            return []

    def is_in_watchlist(self, ticker: str) -> bool:
        """Check if ticker is in watchlist."""
        ticker = ticker.upper().strip()
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM watchlist WHERE ticker = ?", (ticker,))
                return cursor.fetchone() is not None
        except Exception:
            return False

    def export_watchlist_to_csv(self, filepath: str) -> Tuple[bool, str]:
        """Export watchlist to CSV."""
        try:
            import pandas as pd
            with self._get_connection() as conn:
                df = pd.read_sql_query("SELECT * FROM watchlist ORDER BY added_at DESC", conn)
                df.to_csv(filepath, index=False)
                return True, f"Watchlist exported to {filepath}"
        except Exception as e:
            return False, f"Export failed: {str(e)}"

    # ==================== PORTFOLIO METHODS ====================

    def add_to_portfolio(self, ticker: str, quantity: float, avg_buy_price: float) -> Tuple[bool, str]:
        """Add or update a stock in the portfolio."""
        ticker = ticker.upper().strip()
        if not ticker:
            return False, "Ticker cannot be empty."
        if quantity <= 0:
            return False, "Quantity must be greater than 0."
        if avg_buy_price <= 0:
            return False, "Average buy price must be greater than 0."

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Check if already exists
                cursor.execute("SELECT quantity, avg_buy_price FROM portfolio WHERE ticker = ?", (ticker,))
                row = cursor.fetchone()

                if row:
                    # Update existing - calculate new average
                    old_qty = row["quantity"]
                    old_price = row["avg_buy_price"]
                    total_qty = old_qty + quantity
                    total_cost = (old_qty * old_price) + (quantity * avg_buy_price)
                    new_avg = total_cost / total_qty if total_qty > 0 else 0

                    cursor.execute(
                        """UPDATE portfolio 
                           SET quantity = ?, avg_buy_price = ?, updated_at = ?
                           WHERE ticker = ?""",
                        (total_qty, new_avg, datetime.now().isoformat(), ticker)
                    )
                    msg = f"Updated {ticker}: {total_qty} shares at avg ${new_avg:.2f}"
                else:
                    cursor.execute(
                        "INSERT INTO portfolio (ticker, quantity, avg_buy_price) VALUES (?, ?, ?)",
                        (ticker, quantity, avg_buy_price)
                    )
                    msg = f"Added {ticker}: {quantity} shares at ${avg_buy_price:.2f}"

                conn.commit()
                return True, msg
        except Exception as e:
            return False, f"Error adding {ticker}: {str(e)}"

    def remove_from_portfolio(self, ticker: str) -> Tuple[bool, str]:
        """Remove a stock from the portfolio."""
        ticker = ticker.upper().strip()
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM portfolio WHERE ticker = ?", (ticker,))
                conn.commit()
                if cursor.rowcount > 0:
                    return True, f"{ticker} removed from portfolio."
                return False, f"{ticker} not found in portfolio."
        except Exception as e:
            return False, f"Error removing {ticker}: {str(e)}"

    def get_portfolio(self) -> List[Dict]:
        """Get all portfolio holdings."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM portfolio ORDER BY added_at DESC")
                return [dict(row) for row in cursor.fetchall()]
        except Exception:
            return []

    def update_portfolio_quantity(self, ticker: str, quantity: float) -> Tuple[bool, str]:
        """Update quantity for a portfolio holding."""
        ticker = ticker.upper().strip()
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE portfolio SET quantity = ?, updated_at = ? WHERE ticker = ?",
                    (quantity, datetime.now().isoformat(), ticker)
                )
                conn.commit()
                if cursor.rowcount > 0:
                    return True, f"Updated {ticker} quantity to {quantity}"
                return False, f"{ticker} not found in portfolio."
        except Exception as e:
            return False, f"Error updating {ticker}: {str(e)}"

    def export_portfolio_to_csv(self, filepath: str) -> Tuple[bool, str]:
        """Export portfolio to CSV."""
        try:
            import pandas as pd
            with self._get_connection() as conn:
                df = pd.read_sql_query("SELECT * FROM portfolio ORDER BY added_at DESC", conn)
                df.to_csv(filepath, index=False)
                return True, f"Portfolio exported to {filepath}"
        except Exception as e:
            return False, f"Export failed: {str(e)}"

# Singleton instance
db = DatabaseManager()
