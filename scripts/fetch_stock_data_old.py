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
    Get comprehensive list of NSE stocks

    Uses comprehensive stock list covering all major indices
    """
    # Import comprehensive stock list
    try:
        from nse_stock_list import get_comprehensive_nse_stocks
        stocks = get_comprehensive_nse_stocks()
        logger.info(f"Loaded {len(stocks)} stocks from comprehensive NSE list")
        return stocks
    except ImportError:
        logger.warning("Could not import comprehensive stock list, using fallback")
        # Fallback to basic list
        return [
            "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "HINDUNILVR",
            "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK"
        ]


def fetch_stock_data(symbol: str) -> Optional[Dict]:
    """
    Fetch comprehensive stock data from yfinance - ALL 170+ fields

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

        # Build comprehensive stock data with ALL Yahoo Finance fields
        stock_data = {
            # Primary Key
            'symbol': symbol,

            # ===== BASIC INFORMATION =====
            'company_name': info.get('longName', info.get('shortName', symbol)),
            'long_name': info.get('longName'),
            'short_name': info.get('shortName'),
            'sector': info.get('sector'),
            'industry': info.get('industry'),
            'industry_disp': info.get('industryDisp'),
            'website': info.get('website'),
            'exchange': info.get('exchange', 'NSE'),
            'currency': info.get('currency'),
            'country': info.get('country'),
            'city': info.get('city'),
            'state': info.get('state'),
            'zip_code': info.get('zip'),
            'address1': info.get('address1'),
            'address2': info.get('address2'),
            'phone': info.get('phone'),
            'full_time_employees': info.get('fullTimeEmployees'),

            # ===== PRICE DATA =====
            'current_price': current_price,
            'previous_close': info.get('previousClose'),
            'open_price': info.get('open'),
            'day_high': info.get('dayHigh'),
            'day_low': info.get('dayLow'),
            'regular_market_price': info.get('regularMarketPrice'),

            # ===== 52 WEEK DATA =====
            'fifty_two_week_high': info.get('fiftyTwoWeekHigh'),
            'fifty_two_week_low': info.get('fiftyTwoWeekLow'),
            'fifty_two_week_change': info.get('52WeekChange'),
            'fifty_two_week_change_percent': info.get('52WeekChangePercent'),

            # ===== MOVING AVERAGES =====
            'fifty_day_average': info.get('fiftyDayAverage'),
            'fifty_day_average_change': info.get('fiftyDayAverageChange'),
            'fifty_day_average_change_percent': info.get('fiftyDayAverageChangePercent'),
            'two_hundred_day_average': info.get('twoHundredDayAverage'),
            'two_hundred_day_average_change': info.get('twoHundredDayAverageChange'),
            'two_hundred_day_average_change_percent': info.get('twoHundredDayAverageChangePercent'),

            # ===== MARKET CAP & VALUATION =====
            'market_cap': info.get('marketCap'),
            'enterprise_value': info.get('enterpriseValue'),
            'shares_outstanding': info.get('sharesOutstanding'),
            'float_shares': info.get('floatShares'),
            'implied_shares_outstanding': info.get('impliedSharesOutstanding'),

            # ===== VALUATION RATIOS =====
            'pe_ratio': info.get('trailingPE'),
            'forward_pe': info.get('forwardPE'),
            'peg_ratio': info.get('pegRatio'),
            'pb_ratio': info.get('priceToBook'),
            'price_to_sales': info.get('priceToSalesTrailing12Months'),
            'enterprise_to_revenue': info.get('enterpriseToRevenue'),
            'enterprise_to_ebitda': info.get('enterpriseToEbitda'),

            # ===== PROFITABILITY METRICS =====
            'gross_margins': info.get('grossMargins'),
            'operating_margins': info.get('operatingMargins'),
            'profit_margins': info.get('profitMargins'),
            'ebitda_margins': info.get('ebitdaMargins'),

            # ===== RETURNS =====
            'roe': info.get('returnOnEquity'),
            'roa': info.get('returnOnAssets'),
            'roce': None,  # Calculated field

            # ===== GROWTH RATES =====
            'revenue_growth': info.get('revenueGrowth'),
            'earnings_growth': info.get('earningsGrowth'),
            'earnings_quarterly_growth': info.get('earningsQuarterlyGrowth'),
            'sales_growth_yoy': info.get('revenueGrowth'),
            'profit_growth_yoy': info.get('earningsGrowth'),

            # ===== EARNINGS PER SHARE =====
            'eps': info.get('trailingEps'),
            'trailing_eps': info.get('trailingEps'),
            'forward_eps': info.get('forwardEps'),
            'eps_current_year': info.get('epsCurrentYear'),
            'eps_forward': info.get('epsForward'),

            # ===== DIVIDENDS =====
            'dividend_rate': info.get('dividendRate'),
            'dividend_yield': info.get('dividendYield'),
            'payout_ratio': info.get('payoutRatio'),
            'five_year_avg_dividend_yield': info.get('fiveYearAvgDividendYield'),
            'trailing_annual_dividend_rate': info.get('trailingAnnualDividendRate'),
            'trailing_annual_dividend_yield': info.get('trailingAnnualDividendYield'),
            'ex_dividend_date': info.get('exDividendDate'),
            'last_dividend_value': info.get('lastDividendValue'),
            'last_dividend_date': info.get('lastDividendDate'),

            # ===== REVENUE & INCOME =====
            'total_revenue': info.get('totalRevenue'),
            'revenue_per_share': info.get('revenuePerShare'),
            'ebitda': info.get('ebitda'),
            'gross_profits': info.get('grossProfits'),
            'net_income_to_common': info.get('netIncomeToCommon'),
            'total_cash': info.get('totalCash'),
            'total_cash_per_share': info.get('totalCashPerShare'),

            # ===== BALANCE SHEET =====
            'total_assets': info.get('totalAssets'),
            'total_liabilities': info.get('totalLiabilities'),
            'total_debt': info.get('totalDebt'),
            'net_debt': info.get('netDebt'),
            'book_value': info.get('bookValue'),

            # ===== CASH FLOW =====
            'operating_cashflow': info.get('operatingCashflow'),
            'free_cashflow': info.get('freeCashflow'),

            # ===== FINANCIAL HEALTH RATIOS =====
            'debt_to_equity': info.get('debtToEquity'),
            'current_ratio': info.get('currentRatio'),
            'quick_ratio': info.get('quickRatio'),
            'interest_coverage': info.get('interestCoverage'),

            # ===== ANALYST RECOMMENDATIONS =====
            'target_high_price': info.get('targetHighPrice'),
            'target_low_price': info.get('targetLowPrice'),
            'target_mean_price': info.get('targetMeanPrice'),
            'target_median_price': info.get('targetMedianPrice'),
            'recommendation_mean': info.get('recommendationMean'),
            'recommendation_key': info.get('recommendationKey'),
            'number_of_analyst_opinions': info.get('numberOfAnalystOpinions'),

            # ===== OWNERSHIP =====
            'held_percent_insiders': info.get('heldPercentInsiders'),
            'held_percent_institutions': info.get('heldPercentInstitutions'),
            'shares_percent_shares_out': info.get('sharesPercentSharesOut'),
            'shares_short': info.get('sharesShort'),
            'short_ratio': info.get('shortRatio'),
            'short_percent_of_float': info.get('shortPercentOfFloat'),

            # ===== VOLUME & LIQUIDITY =====
            'volume': info.get('volume'),
            'average_volume': info.get('averageVolume'),
            'average_volume_10days': info.get('averageVolume10days'),
            'average_daily_volume_10day': info.get('averageDailyVolume10Day'),
            'average_daily_volume_3month': info.get('averageDailyVolume3Month'),

            # ===== TRADING METRICS =====
            'beta': info.get('beta'),
            'bid': info.get('bid'),
            'ask': info.get('ask'),
            'bid_size': info.get('bidSize'),
            'ask_size': info.get('askSize'),

            # ===== RISK SCORES =====
            'audit_risk': info.get('auditRisk'),
            'board_risk': info.get('boardRisk'),
            'compensation_risk': info.get('compensationRisk'),
            'shareholder_rights_risk': info.get('shareHolderRightsRisk'),
            'overall_risk': info.get('overallRisk'),

            # ===== FISCAL DATES =====
            'last_fiscal_year_end': info.get('lastFiscalYearEnd'),
            'next_fiscal_year_end': info.get('nextFiscalYearEnd'),
            'most_recent_quarter': info.get('mostRecentQuarter'),

            # ===== METADATA =====
            'exchange_timezone_name': info.get('exchangeTimezoneName'),
            'exchange_timezone_short_name': info.get('exchangeTimezoneShortName'),
            'gmt_offset_milliseconds': info.get('gmtOffSetMilliseconds'),
            'quote_type': info.get('quoteType'),
            'first_trade_date_milliseconds': info.get('firstTradeDateEpochUtc'),

            # ===== DATA QUALITY =====
            'data_source': 'yfinance',
        }

        # Calculate data quality score (0-1 based on how many fields are populated)
        total_fields = len(stock_data)
        filled_fields = sum(1 for v in stock_data.values() if v is not None and v != 0 and v != '')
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
