#!/usr/bin/env python3
"""
Comprehensive NSE Stock Data Updater
Single script to fetch and update all NSE stock data

Usage:
    python3 update_stock_data.py              # Update all stocks
    python3 update_stock_data.py --quick      # Update top 200 stocks only
    python3 update_stock_data.py --symbols RELIANCE,TCS,INFY  # Update specific stocks
"""

import sys
import os
import argparse

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import yfinance as yf
from database import StockDatabase
import logging
from typing import Dict, Optional, List
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_comprehensive_nse_stocks() -> List[str]:
    """
    Returns comprehensive list of NSE stock symbols (2000+ stocks)
    Fetches from complete NSE equity list file
    """

    # Try to load from complete NSE stocks file
    script_dir = os.path.dirname(__file__)
    stock_file = os.path.join(script_dir, 'complete_nse_stocks.txt')

    if os.path.exists(stock_file):
        try:
            with open(stock_file, 'r') as f:
                stocks = [line.strip() for line in f if line.strip()]
            logger.info(f"Loaded {len(stocks)} stocks from complete NSE list")
            return stocks
        except Exception as e:
            logger.warning(f"Could not load complete NSE list: {e}")

    # Fallback to curated list if file not found
    logger.info("Using fallback curated list")

    # NIFTY 50
    nifty_50 = [
        "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
        "BAJAJ-AUTO", "BAJAJFINSV", "BAJFINANCE", "BHARTIARTL", "BPCL",
        "BRITANNIA", "CIPLA", "COALINDIA", "DIVISLAB", "DRREDDY",
        "EICHERMOT", "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE",
        "HEROMOTOCO", "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK",
        "INFY", "ITC", "JSWSTEEL", "KOTAKBANK", "LT",
        "M&M", "MARUTI", "NESTLEIND", "NTPC", "ONGC",
        "POWERGRID", "RELIANCE", "SBIN", "SBILIFE", "SHREECEM",
        "SUNPHARMA", "TATAMOTORS", "TATASTEEL", "TCS", "TECHM",
        "TITAN", "ULTRACEMCO", "UPL", "WIPRO", "TATACONSUM"
    ]

    # NIFTY NEXT 50
    nifty_next_50 = [
        "ACC", "AMBUJACEM", "BANDHANBNK", "BERGEPAINT", "BEL",
        "BOSCHLTD", "CHOLAFIN", "COLPAL", "DABUR", "DLF",
        "GAIL", "GODREJCP", "HAVELLS", "HDFCAMC", "ICICIGI",
        "ICICIPRULI", "INDIGO", "JINDALSTEL", "LICHSGFIN", "LUPIN",
        "MARICO", "MCDOWELL-N", "MUTHOOTFIN", "NMDC", "NYKAA",
        "PAGEIND", "PIDILITIND", "PNB", "SAIL", "SBICARD",
        "SHRIRAMFIN", "SIEMENS", "TATAPOWER", "TORNTPHARM", "TRENT",
        "VEDL", "VOLTAS", "ZOMATO", "AUROPHARMA", "BIOCON"
    ]

    # NIFTY MIDCAP (Top 100)
    midcap = [
        "ABCAPITAL", "ABFRL", "ALKEM", "ASHOKLEY", "ASTRAL",
        "AUBANK", "BALKRISIND", "BATAINDIA", "BHARATFORG", "CANBK",
        "COFORGE", "CROMPTON", "CUMMINSIND", "DIXON", "DMART",
        "EXIDEIND", "FEDERALBNK", "GLENMARK", "GMRINFRA", "GODREJPROP",
        "GUJGASLTD", "HAL", "HINDCOPPER", "HINDPETRO", "HONAUT",
        "IDFCFIRSTB", "INDHOTEL", "IOC", "IPCALAB", "IRCTC",
        "IRFC", "JUBLFOOD", "KPITTECH", "LALPATHLAB", "LAURUSLABS",
        "LTIM", "LTTS", "MANAPPURAM", "MAXHEALTH", "METROPOLIS",
        "MGL", "MFSL", "MPHASIS", "MRF", "NATIONALUM",
        "OBEROIRLTY", "OFSS", "OIL", "PETRONET", "PHOENIXLTD",
        "PIIND", "POLYCAB", "PRESTIGE", "RAMCOCEM", "RECLTD",
        "SRTRANSFIN", "SUNTV", "TATACHEM", "TATACOMM", "TATAELXSI",
        "TVSMOTOR", "UBL", "UNIONBANK", "VBL", "YESBANK",
        "ZEEL", "ZENSARTECH", "ABSLAMC", "APLAPOLLO", "CREDITACC",
        "DEEPAKNTR", "INDIACEM", "INDIAMART", "JKCEMENT", "KOLTEPATIL"
    ]

    # NIFTY SMALLCAP (Top 150)
    smallcap = [
        "3MINDIA", "AAVAS", "ABBOTINDIA", "AEGISCHEM", "AFFLE",
        "AIAENG", "AJANTPHARM", "AKZOINDIA", "ALEMBICPHARMA", "ALKYLAMINE",
        "AMARAJABAT", "AMBER", "AMRUTANJAN", "ANGELONE", "ANURAS",
        "APARINDS", "APOLLOTYRE", "ASAHIINDIA", "ASTERDM", "ASTRAZEN",
        "ATUL", "AVANTIFEED", "BAJAJHLDNG", "BALAMINES", "BALRAMCHIN",
        "BASF", "BEML", "BHEL", "BIRLACORPN", "BLUESTARCO",
        "BRIGADE", "BSOFT", "CAMPUS", "CANFINHOME", "CAPLIPOINT",
        "CARBORUNIV", "CASTROLIND", "CDSL", "CEATLTD", "CENTURYTEX",
        "CERA", "CHAMBLFERT", "CHOLAHLDNG", "CIGNITITEC", "CLEAN",
        "CONCOR", "COROMANDEL", "COSMOFILMS", "CREDITACC", "CRISIL",
        "CROWN", "CSBBANK", "CUB", "CYIENT", "DATAPATTNS",
        "DCBBANK", "DCMSHRIRAM", "DEEPAKFERT", "DELHIVERY", "DELTACORP",
        "DHAMPURSUG", "DHANUKA", "DICIND", "DISHTV", "DIXON",
        "DOLLAR", "DREDGECORP", "EASEMYTRIP", "ECLERX", "EDELWEISS",
        "EIDPARRY", "ELECON", "ELECTCAST", "ELGIEQUIP", "EMAMILTD",
        "EMUDHRA", "ENDURANCE", "ENGINERSIN", "EQUITAS", "ERIS",
        "ESCORTS", "ESABINDIA", "ESTER", "EVEREADY", "EVERESTIND",
        "FDC", "FIEMIND", "FINCABLES", "FINPIPE", "FLUOROCHEM",
        "FORCEMOT", "FORTIS", "GABRIEL", "GAIL", "GANESH",
        "GARFIBRES", "GEPIL", "GESHIP", "GILLETTE", "GLAND",
        "GLAXO", "GODFRYPHLP", "GPPL", "GRANULES", "GRAPHITE",
        "GREAVESCOT", "GREENPANEL", "GRINDWELL", "GRSE", "GSKCONS",
        "GULFOILLUB", "HAPPSTMNDS", "HATHWAY", "HATSUN", "HEIDELBERG",
        "HFCL", "HGS", "HINDZINC", "HIMATSEIDE", "HOMEFIRST",
        "HUDCO", "IDBI", "IDFC", "IFBIND", "IIFL",
        "INDIANB", "INDIGOPNTS", "INDOCO", "INFIBEAM", "INGERRAND",
        "INOXWIND", "IRB", "IRCON", "ISEC", "JBCHEPHARM",
        "JKPAPER", "JMFINANCIL", "JSLHISAR", "JYOTHYLAB", "KAJARIACER",
        "KALYANKJIL", "KANSAINER", "KEI", "KIOCL", "KIRLOSENG",
        "KIRLOSBROS", "KITEX", "KRBL", "KSB", "KSBL"
    ]

    # IT & Technology
    it_tech = [
        "MASTEK", "NIITLTD", "PERSISTENT", "ROUTE", "RSSOFTWARE",
        "SONATSOFTW", "ZENSAR", "HEXAWARE", "MINDTREE"
    ]

    # Banking & Finance
    banking = [
        "BAJAJHLDNG", "EQUITAS", "RBL", "INDHOTEL"
    ]

    # Pharma & Healthcare
    pharma = [
        "APLLTD", "CADILAHC", "NATCOPHARM", "PFIZER", "SANOFI",
        "STARHEALTH", "ZYDUSLIFE"
    ]

    # Auto & Components
    auto = [
        "MAHINDCIE", "SONA", "SPARC", "SUPRAJIT", "TIINDIA"
    ]

    # FMCG & Consumer
    fmcg = [
        "EMAMILTD", "HONASA", "JYOTHYLAB", "RADICO", "VARUN"
    ]

    # Cement & Construction
    cement = [
        "DALMIACEM", "JKLAKSHMI", "STARCEMENT", "NBCC", "NCC", "WELCORP"
    ]

    # Metals & Mining
    metals = [
        "RATNAMANI", "WELSPUNIND", "HINDZINC", "NATIONALUM"
    ]

    # Energy & Power
    energy = [
        "ADANIGREEN", "ADANIPOWER", "SJVN", "TORNTPOWER"
    ]

    # Telecom & Media
    telecom = [
        "HATHWAY", "JUSTDIAL", "NAVNETEDUL"
    ]

    # Real Estate
    realestate = [
        "IBREALEST", "LODHA", "OBEROI", "SOBHA", "SUNTECK"
    ]

    # Combine all and remove duplicates
    all_stocks = list(set(
        nifty_50 + nifty_next_50 + midcap + smallcap + it_tech +
        banking + pharma + auto + fmcg + cement + metals +
        energy + telecom + realestate
    ))

    return sorted(all_stocks)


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
            'roce': None,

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

        # Calculate data quality score
        total_fields = len(stock_data)
        filled_fields = sum(1 for v in stock_data.values() if v is not None and v != 0 and v != '')
        stock_data['data_quality_score'] = filled_fields / total_fields

        return stock_data

    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {e}")
        return None


def populate_database(stock_list: List[str], batch_size: int = 10, delay: float = 0.5):
    """
    Populate database with stock data

    Args:
        stock_list: List of stock symbols to fetch
        batch_size: Number of stocks to process before progress update
        delay: Delay in seconds between API calls
    """
    db = StockDatabase()

    logger.info(f"Starting to fetch data for {len(stock_list)} stocks...")

    success_count = 0
    fail_count = 0

    for i, symbol in enumerate(stock_list, 1):
        logger.info(f"[{i}/{len(stock_list)}] Fetching {symbol}...")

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

        # Progress updates
        if i % batch_size == 0:
            logger.info(f"Progress: {i}/{len(stock_list)} ({success_count} success, {fail_count} failed)")
            time.sleep(delay)

    # Final stats
    stats = db.get_stats()
    logger.info(f"\n{'='*60}")
    logger.info(f"Database update complete!")
    logger.info(f"Total stocks in DB: {stats['total_stocks']}")
    logger.info(f"Success: {success_count}, Failed: {fail_count}")
    logger.info(f"Last updated: {stats['last_updated']}")
    logger.info(f"{'='*60}")

    db.close()


def main():
    parser = argparse.ArgumentParser(description='Update NSE stock database')
    parser.add_argument('--quick', action='store_true', help='Update top 200 stocks only')
    parser.add_argument('--symbols', type=str, help='Comma-separated list of specific symbols')

    args = parser.parse_args()

    if args.symbols:
        # Update specific symbols
        symbols = [s.strip().upper() for s in args.symbols.split(',')]
        logger.info(f"Updating {len(symbols)} specific stocks: {symbols}")
    elif args.quick:
        # Quick update - top 200 stocks
        all_stocks = get_comprehensive_nse_stocks()
        symbols = all_stocks[:200]
        logger.info(f"Quick update: Top 200 stocks")
    else:
        # Full update - all stocks
        symbols = get_comprehensive_nse_stocks()
        logger.info(f"Full update: All {len(symbols)} stocks")

    populate_database(symbols)


if __name__ == "__main__":
    main()
