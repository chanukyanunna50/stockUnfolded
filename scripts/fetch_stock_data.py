"""
Script to fetch stock data from Yahoo Finance and populate database
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import yfinance as yf
from database import StockDatabase
import logging
from typing import Dict, Optional
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_nse_stock_list() -> list:
    """
    Get list of NSE stocks

    For now, using a curated list of liquid stocks.
    TODO: Integrate NSEPython or scrape NSE website for complete list
    """
    # Top 200 NSE stocks by market cap (curated list)
    # This should be replaced with dynamic fetching from NSE
    stocks = [
        # Nifty 50
        "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "HINDUNILVR", "ITC", "SBIN",
        "BHARTIARTL", "KOTAKBANK", "LT", "AXISBANK", "ASIANPAINT", "MARUTI", "SUNPHARMA",
        "TITAN", "BAJFINANCE", "ULTRACEMCO", "NESTLEIND", "WIPRO", "HCLTECH", "BAJAJFINSV",
        "ADANIENT", "ONGC", "NTPC", "POWERGRID", "COALINDIA", "M&M", "TATASTEEL", "JSWSTEEL",
        "INDUSINDBK", "TECHM", "GRASIM", "HINDALCO", "TATAMOTORS", "EICHERMOT", "DRREDDY",
        "CIPLA", "APOLLOHOSP", "DIVISLAB", "TATACONSUM", "BRITANNIA", "HEROMOTOCO", "BAJAJ-AUTO",

        # Nifty Next 50
        "ADANIPORTS", "GODREJCP", "SBILIFE", "PIDILITIND", "SIEMENS", "DLF", "GAIL", "AMBUJACEM",
        "ACC", "BOSCHLTD", "DABUR", "HAVELLS", "LUPIN", "BERGEPAINT", "MARICO", "COLPAL",
        "BANDHANBNK", "ICICIGI", "HDFCLIFE", "SBICARD", "JINDALSTEL", "VEDL", "SAIL", "NMDC",
        "LICHSGFIN", "PAGEIND", "MCDOWELL-N", "AUROPHARMA", "TORNTPHARM", "BIOCON",

        # Mid-caps
        "LTTS", "COFORGE", "PERSISTENT", "MPHASIS", "MINDTREE", "OFSS", "LTIM", "TECHM",
        "FEDERALBNK", "IDFCFIRSTB", "BANDHANBNK", "AUBANK", "CHOLAFIN", "MUTHOOTFIN",
        "TVSMOTOR", "ESCORTS", "ASHOKLEY", "BALKRISIND", "MOTHERSON", "EXIDEIND",
        "ALKEM", "IPCALAB", "LALPATHLAB", "METROPOLIS", "AUROPHARMA", "LAURUSLABS",
        "POLYCAB", "CROMPTON", "VOLTAS", "WHIRLPOOL", "DIXON", "AMBER",
        "ABCAPITAL", "MFSL", "RECLTD", "IRFC", "IRCTC", "CONCOR",
        "RAMCOCEM", "ULTRACEMCO", "SHREECEM", "JKCEMENT", "DALMIACEM",

        # Small-caps with good data
        "ROUTE", "ZENSARTECH", "SONATSOFTW", "HAPPSTMNDS", "PERSISTENT",
        "CANBK", "UNIONBANK", "BANKBARODA", "PNB", "INDHOTEL",
        "JUBLFOOD", "VBL", "VARUN", "TATAELXSI", "KPITTECH"
    ]

    return stocks


def fetch_stock_data(symbol: str) -> Optional[Dict]:
    """
    Fetch comprehensive stock data from yfinance

    Returns dictionary with all available metrics or None if failed
    """
    try:
        # Add .NS suffix for NSE stocks
        ticker_symbol = f"{symbol}.NS" if not symbol.endswith(('.NS', '.BO')) else symbol
        stock = yf.Ticker(ticker_symbol)

        # Get basic info
        info = stock.info

        # Get historical data for price
        hist = stock.history(period='1d')
        if hist.empty:
            logger.warning(f"No historical data for {symbol}")
            return None

        current_price = hist['Close'].iloc[-1]

        # Get financial statements
        try:
            financials = stock.financials
            balance_sheet = stock.balance_sheet
            cashflow = stock.cashflow
        except:
            financials = balance_sheet = cashflow = None
            logger.warning(f"Could not fetch financial statements for {symbol}")

        # Build comprehensive stock data
        stock_data = {
            # Basic info
            'symbol': symbol,
            'company_name': info.get('longName', info.get('shortName', symbol)),
            'sector': info.get('sector'),
            'industry': info.get('industry'),
            'exchange': 'NSE',

            # Price & Valuation
            'current_price': current_price,
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('trailingPE') or info.get('forwardPE'),
            'pb_ratio': info.get('priceToBook'),
            'price_to_sales': info.get('priceToSalesTrailing12Months'),
            'dividend_yield': info.get('dividendYield', 0),

            # Profitability
            'roe': info.get('returnOnEquity'),
            'roce': None,  # Not directly available in yfinance
            'operating_margin': info.get('operatingMargins'),
            'net_profit_margin': info.get('profitMargins'),
            'ebitda_margin': info.get('ebitdaMargins'),

            # Growth
            'sales_growth_yoy': info.get('revenueGrowth'),
            'profit_growth_yoy': info.get('earningsGrowth'),
            'eps_growth_yoy': info.get('earningsQuarterlyGrowth'),

            # Financial Health
            'debt_to_equity': info.get('debtToEquity'),
            'current_ratio': info.get('currentRatio'),
            'interest_coverage': None,  # Calculate from financials if available

            # Ownership (convert to percentage)
            'promoter_holding': None,  # Not in yfinance, need NSE data
            'fii_holding': None,
            'dii_holding': None,
            'public_holding': None,

            # Financials (in original currency)
            'total_revenue': info.get('totalRevenue'),
            'operating_expenses': info.get('operatingExpenses'),
            'total_expenses': info.get('totalExpenses'),
            'ebitda': info.get('ebitda'),
            'net_profit': info.get('netIncomeToCommon'),
            'total_assets': info.get('totalAssets'),
            'total_liabilities': info.get('totalDebt'),

            # Additional
            'book_value': info.get('bookValue'),
            'eps': info.get('trailingEps'),
            'face_value': None,  # Not in yfinance
        }

        # Calculate data quality score (0-1 based on how many fields are populated)
        total_fields = len(stock_data)
        filled_fields = sum(1 for v in stock_data.values() if v is not None and v != 0)
        stock_data['data_quality_score'] = filled_fields / total_fields

        return stock_data

    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {e}")
        return None


def populate_database(batch_size: int = 10, delay: float = 1.0):
    """
    Populate database with stock data

    Args:
        batch_size: Number of stocks to process before committing
        delay: Delay in seconds between API calls (to avoid rate limiting)
    """
    db = StockDatabase()
    stocks = get_nse_stock_list()

    logger.info(f"Starting to fetch data for {len(stocks)} stocks...")

    success_count = 0
    fail_count = 0

    for i, symbol in enumerate(stocks, 1):
        logger.info(f"[{i}/{len(stocks)}] Fetching {symbol}...")

        stock_data = fetch_stock_data(symbol)

        if stock_data:
            if db.insert_stock(stock_data):
                success_count += 1
                logger.info(f"✓ {symbol} - Quality: {stock_data['data_quality_score']:.2%}")
            else:
                fail_count += 1
                logger.error(f"✗ Failed to insert {symbol}")
        else:
            fail_count += 1
            logger.warning(f"✗ No data for {symbol}")

        # Rate limiting
        if i % batch_size == 0:
            logger.info(f"Progress: {i}/{len(stocks)} ({success_count} success, {fail_count} failed)")
            time.sleep(delay)

    # Final stats
    stats = db.get_stats()
    logger.info(f"\n{'='*60}")
    logger.info(f"Database population complete!")
    logger.info(f"Total stocks in DB: {stats['total_stocks']}")
    logger.info(f"Success: {success_count}, Failed: {fail_count}")
    logger.info(f"Last updated: {stats['last_updated']}")
    logger.info(f"{'='*60}")

    db.close()


if __name__ == "__main__":
    populate_database(batch_size=10, delay=0.5)
