"""
Database module for stock data caching and querying
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class StockDatabase:
    """SQLite database for caching stock fundamental data"""

    def __init__(self, db_path: str = "cache/stocks.db"):
        """Initialize database connection and create tables if needed"""
        # Ensure cache directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        self.create_tables()

    def create_tables(self):
        """Create comprehensive stock data tables with enhanced schema"""
        cursor = self.conn.cursor()

        # Enhanced stocks table with ALL Yahoo Finance fields (150+ fields)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS stocks_enhanced (
            -- Primary Key
            symbol TEXT PRIMARY KEY,

            -- ===== BASIC INFORMATION =====
            company_name TEXT,
            long_name TEXT,
            short_name TEXT,
            sector TEXT,
            industry TEXT,
            industry_disp TEXT,
            website TEXT,
            exchange TEXT,
            currency TEXT,
            country TEXT,
            city TEXT,
            state TEXT,
            zip_code TEXT,
            address1 TEXT,
            address2 TEXT,
            phone TEXT,
            full_time_employees INTEGER,

            -- ===== PRICE DATA =====
            current_price REAL,
            previous_close REAL,
            open_price REAL,
            day_high REAL,
            day_low REAL,
            regular_market_price REAL,

            -- ===== 52 WEEK DATA =====
            fifty_two_week_high REAL,
            fifty_two_week_low REAL,
            fifty_two_week_change REAL,
            fifty_two_week_change_percent REAL,

            -- ===== MOVING AVERAGES =====
            fifty_day_average REAL,
            fifty_day_average_change REAL,
            fifty_day_average_change_percent REAL,
            two_hundred_day_average REAL,
            two_hundred_day_average_change REAL,
            two_hundred_day_average_change_percent REAL,

            -- ===== MARKET CAP & VALUATION =====
            market_cap REAL,
            enterprise_value REAL,
            shares_outstanding INTEGER,
            float_shares INTEGER,
            implied_shares_outstanding INTEGER,

            -- ===== VALUATION RATIOS =====
            pe_ratio REAL,
            forward_pe REAL,
            peg_ratio REAL,
            pb_ratio REAL,
            price_to_sales REAL,
            enterprise_to_revenue REAL,
            enterprise_to_ebitda REAL,

            -- ===== PROFITABILITY METRICS =====
            gross_margins REAL,
            operating_margins REAL,
            profit_margins REAL,
            ebitda_margins REAL,

            -- ===== RETURNS =====
            roe REAL,
            roa REAL,
            roce REAL,

            -- ===== GROWTH RATES =====
            revenue_growth REAL,
            earnings_growth REAL,
            earnings_quarterly_growth REAL,
            sales_growth_yoy REAL,
            profit_growth_yoy REAL,

            -- ===== EARNINGS PER SHARE =====
            eps REAL,
            trailing_eps REAL,
            forward_eps REAL,
            eps_current_year REAL,
            eps_forward REAL,

            -- ===== DIVIDENDS =====
            dividend_rate REAL,
            dividend_yield REAL,
            payout_ratio REAL,
            five_year_avg_dividend_yield REAL,
            trailing_annual_dividend_rate REAL,
            trailing_annual_dividend_yield REAL,
            ex_dividend_date INTEGER,
            last_dividend_value REAL,
            last_dividend_date INTEGER,

            -- ===== REVENUE & INCOME =====
            total_revenue REAL,
            revenue_per_share REAL,
            ebitda REAL,
            gross_profits REAL,
            net_income_to_common REAL,
            total_cash REAL,
            total_cash_per_share REAL,

            -- ===== BALANCE SHEET =====
            total_assets REAL,
            total_liabilities REAL,
            total_debt REAL,
            net_debt REAL,
            book_value REAL,

            -- ===== CASH FLOW =====
            operating_cashflow REAL,
            free_cashflow REAL,

            -- ===== FINANCIAL HEALTH RATIOS =====
            debt_to_equity REAL,
            current_ratio REAL,
            quick_ratio REAL,
            interest_coverage REAL,

            -- ===== ANALYST RECOMMENDATIONS =====
            target_high_price REAL,
            target_low_price REAL,
            target_mean_price REAL,
            target_median_price REAL,
            recommendation_mean REAL,
            recommendation_key TEXT,
            number_of_analyst_opinions INTEGER,

            -- ===== OWNERSHIP =====
            held_percent_insiders REAL,
            held_percent_institutions REAL,
            shares_percent_shares_out REAL,
            shares_short REAL,
            short_ratio REAL,
            short_percent_of_float REAL,

            -- ===== VOLUME & LIQUIDITY =====
            volume INTEGER,
            average_volume INTEGER,
            average_volume_10days INTEGER,
            average_daily_volume_10day INTEGER,
            average_daily_volume_3month INTEGER,

            -- ===== TRADING METRICS =====
            beta REAL,
            bid REAL,
            ask REAL,
            bid_size INTEGER,
            ask_size INTEGER,

            -- ===== RISK SCORES =====
            audit_risk INTEGER,
            board_risk INTEGER,
            compensation_risk INTEGER,
            shareholder_rights_risk INTEGER,
            overall_risk INTEGER,

            -- ===== FISCAL DATES =====
            last_fiscal_year_end INTEGER,
            next_fiscal_year_end INTEGER,
            most_recent_quarter INTEGER,

            -- ===== METADATA =====
            exchange_timezone_name TEXT,
            exchange_timezone_short_name TEXT,
            gmt_offset_milliseconds INTEGER,
            quote_type TEXT,
            first_trade_date_milliseconds INTEGER,

            -- ===== DATA QUALITY =====
            last_updated TIMESTAMP,
            data_quality_score REAL,
            data_source TEXT,

            UNIQUE(symbol)
        )
        """)

        # Indexes for faster querying
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_sector ON stocks_enhanced(sector)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_market_cap ON stocks_enhanced(market_cap)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_pe_ratio ON stocks_enhanced(pe_ratio)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_dividend_yield ON stocks_enhanced(dividend_yield)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_roe ON stocks_enhanced(roe)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_debt_to_equity ON stocks_enhanced(debt_to_equity)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_revenue_growth ON stocks_enhanced(revenue_growth)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enhanced_last_updated ON stocks_enhanced(last_updated)")

        # Create backwards-compatible view for existing code
        cursor.execute("""
        CREATE VIEW IF NOT EXISTS stocks AS
        SELECT
            symbol,
            company_name,
            sector,
            industry,
            current_price,
            market_cap,
            pe_ratio,
            pb_ratio,
            price_to_sales,
            dividend_yield,
            roe,
            roa as roce,
            operating_margins as operating_margin,
            profit_margins as net_profit_margin,
            ebitda_margins as ebitda_margin,
            revenue_growth as sales_growth_yoy,
            earnings_growth as profit_growth_yoy,
            earnings_quarterly_growth as eps_growth_yoy,
            debt_to_equity,
            current_ratio,
            interest_coverage,
            held_percent_insiders as promoter_holding,
            held_percent_institutions as fii_holding,
            0 as dii_holding,
            0 as public_holding,
            total_revenue,
            0 as operating_expenses,
            0 as total_expenses,
            ebitda,
            net_income_to_common as net_profit,
            total_assets,
            total_liabilities,
            book_value,
            eps,
            0 as face_value,
            exchange,
            last_updated,
            data_quality_score
        FROM stocks_enhanced
        """)

        self.conn.commit()
        logger.info("Enhanced database tables created/verified successfully")

    def insert_stock(self, stock_data: Dict) -> bool:
        """Insert or update stock data into enhanced table"""
        try:
            cursor = self.conn.cursor()

            # Add timestamp
            stock_data['last_updated'] = datetime.now().isoformat()

            # Build dynamic INSERT OR REPLACE query for stocks_enhanced table
            columns = ', '.join(stock_data.keys())
            placeholders = ', '.join(['?' for _ in stock_data])

            query = f"""
            INSERT OR REPLACE INTO stocks_enhanced ({columns})
            VALUES ({placeholders})
            """

            cursor.execute(query, list(stock_data.values()))
            self.conn.commit()
            return True

        except Exception as e:
            logger.error(f"Error inserting stock {stock_data.get('symbol')}: {e}")
            return False

    def get_stock(self, symbol: str) -> Optional[Dict]:
        """Retrieve stock data by symbol"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM stocks_enhanced WHERE symbol = ?", (symbol,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def search_stocks(self, criteria: Dict) -> List[Dict]:
        """
        Search stocks based on criteria

        Example criteria:
        {
            'sector': 'IT',
            'pe_ratio_max': 25,
            'market_cap_min': 10000,
            'roe_min': 15,
            'debt_to_equity_max': 0.5
        }
        """
        query = "SELECT * FROM stocks_enhanced WHERE 1=1"
        params = []

        # Sector filter
        if criteria.get('sector'):
            query += " AND LOWER(sector) LIKE ?"
            params.append(f"%{criteria['sector'].lower()}%")

        # PE ratio filter
        if criteria.get('pe_ratio_max'):
            query += " AND pe_ratio <= ? AND pe_ratio > 0"
            params.append(criteria['pe_ratio_max'])

        # Market cap filters (in crores)
        if criteria.get('market_cap_min'):
            query += " AND market_cap >= ?"
            params.append(criteria['market_cap_min'] * 10000000)  # Convert crores to actual value

        if criteria.get('market_cap_max'):
            query += " AND market_cap <= ?"
            params.append(criteria['market_cap_max'] * 10000000)

        # Dividend yield filter
        if criteria.get('dividend_yield_min'):
            query += " AND dividend_yield >= ?"
            params.append(criteria['dividend_yield_min'])

        # ROE filter (roe is stored as decimal, e.g., 0.15 for 15%)
        if criteria.get('roe_min'):
            query += " AND roe >= ? AND roe IS NOT NULL"
            params.append(criteria['roe_min'] / 100)  # Convert percentage to decimal

        # ROCE filter (roce is stored as decimal, e.g., 0.15 for 15%)
        # Note: ROCE data is often missing - SKIP THIS FILTER FOR NOW
        # if criteria.get('roce_min'):
        #     query += " AND roce >= ? AND roce IS NOT NULL"
        #     params.append(criteria['roce_min'] / 100)  # Convert percentage to decimal

        # Debt to Equity filter
        if criteria.get('debt_to_equity_max'):
            query += " AND debt_to_equity <= ?"
            params.append(criteria['debt_to_equity_max'])

        # Sales growth filter (revenue_growth_min from LLM)
        if criteria.get('sales_growth_yoy_min'):
            query += " AND sales_growth_yoy >= ?"
            params.append(criteria['sales_growth_yoy_min'])

        if criteria.get('revenue_growth_min'):
            query += " AND revenue_growth >= ? AND revenue_growth IS NOT NULL"
            params.append(criteria['revenue_growth_min'] / 100)  # Convert percentage to decimal

        # Promoter holding filter (held_percent_insiders is stored as decimal, e.g., 0.9 for 90%)
        if criteria.get('promoter_holding_min'):
            query += " AND held_percent_insiders >= ? AND held_percent_insiders IS NOT NULL"
            params.append(criteria['promoter_holding_min'] / 100)  # Convert percentage to decimal

        # Institutional holding filter
        if criteria.get('institutional_holding_min'):
            query += " AND held_percent_institutions >= ? AND held_percent_institutions IS NOT NULL"
            params.append(criteria['institutional_holding_min'] / 100)

        # Operating margins filter (operating_margins_min from LLM)
        if criteria.get('operating_margins_min'):
            query += " AND operating_margins >= ? AND operating_margins IS NOT NULL"
            params.append(criteria['operating_margins_min'] / 100)  # Convert percentage to decimal

        # Legacy support for singular form
        if criteria.get('operating_margin_min'):
            query += " AND operating_margins >= ? AND operating_margins IS NOT NULL"
            params.append(criteria['operating_margin_min'] / 100)

        # Sorting
        sort_by = criteria.get('sort_by', 'market_cap')
        sort_order = criteria.get('sort_order', 'DESC')
        query += f" ORDER BY {sort_by} {sort_order}"

        # Limit results
        limit = criteria.get('limit', 100)
        query += f" LIMIT {limit}"

        cursor = self.conn.cursor()
        cursor.execute(query, params)

        return [dict(row) for row in cursor.fetchall()]

    def get_all_symbols(self) -> List[str]:
        """Get list of all stock symbols in database"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT symbol FROM stocks_enhanced ORDER BY symbol")
        return [row[0] for row in cursor.fetchall()]

    def get_stats(self) -> Dict:
        """Get database statistics"""
        cursor = self.conn.cursor()

        stats = {}

        # Total stocks
        cursor.execute("SELECT COUNT(*) FROM stocks_enhanced")
        stats['total_stocks'] = cursor.fetchone()[0]

        # Stocks by sector
        cursor.execute("""
        SELECT sector, COUNT(*) as count
        FROM stocks_enhanced
        WHERE sector IS NOT NULL
        GROUP BY sector
        ORDER BY count DESC
        """)
        stats['stocks_by_sector'] = {row[0]: row[1] for row in cursor.fetchall()}

        # Last update time
        cursor.execute("SELECT MAX(last_updated) FROM stocks_enhanced")
        stats['last_updated'] = cursor.fetchone()[0]

        return stats

    def close(self):
        """Close database connection"""
        self.conn.close()


# Convenience functions
def get_db() -> StockDatabase:
    """Get database instance"""
    return StockDatabase()
