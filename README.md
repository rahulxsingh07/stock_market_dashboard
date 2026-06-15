# 📈 Stock Market Dashboard

A production-ready, real-time stock market dashboard built with Python, Streamlit, and Yahoo Finance.

## Features

- **Dashboard Home** - Clean modern UI with company info and live market data
- **Live Market Data** - Current price, previous close, open, day high/low, volume, market cap
- **Interactive Charts** - Candlestick charts with 7 time periods (1D to 5Y)
- **Technical Indicators** - SMA 20/50, EMA 20, RSI, MACD, Bollinger Bands
- **Stock Comparison** - Compare up to 5 stocks with percentage performance
- **Watchlist** - Add/remove stocks with SQLite persistence and CSV export
- **Portfolio Tracker** - Track holdings with P&L calculations and allocation charts
- **Top Movers** - Top gainers, losers, and most active stocks
- **Export Features** - Export watchlist and portfolio to CSV
- **Error Handling** - Invalid ticker, API failure, and empty data handling

## Tech Stack

- Python 3.12
- Streamlit
- Pandas
- Plotly
- yfinance
- NumPy
- SQLite

## Installation

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`.

## Project Structure

```
stock_market_dashboard/
├── app.py                  # Main Streamlit application
├── data_fetcher.py         # Yahoo Finance data fetching
├── technical_indicators.py # Technical analysis calculations
├── charts.py               # Plotly chart builders
├── database.py             # SQLite database manager
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── config.toml        # Streamlit theme configuration
└── README.md              # Project documentation
```

## Database Schema

### watchlist
| Column    | Type      | Description              |
|-----------|-----------|--------------------------|
| id        | INTEGER   | Primary key              |
| ticker    | TEXT      | Stock ticker symbol      |
| added_at  | TIMESTAMP | When added               |

### portfolio
| Column        | Type      | Description              |
|---------------|-----------|--------------------------|
| id            | INTEGER   | Primary key              |
| ticker        | TEXT      | Stock ticker symbol      |
| quantity      | REAL      | Number of shares         |
| avg_buy_price | REAL      | Average purchase price   |
| added_at      | TIMESTAMP | When added               |
| updated_at    | TIMESTAMP | Last updated             |

## License

MIT License
