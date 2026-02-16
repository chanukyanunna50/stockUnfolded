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
        """Create comprehensive stock data tables"""
        cursor = self.conn.cursor()

        # Main stocks table with comprehensive fundamental data
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            -- Basic Information
            symbol TEXT PRIMARY KEY,
            company_name TEXT NOT NULL,
            sector TEXT,
            industry TEXT,

            -- Price & Valuation Metrics
            current_price REAL,
            market_cap REAL,
            pe_ratio REAL,
            pb_ratio REAL,
            price_to_sales REAL,
            dividend_yield REAL,

            -- Profitability Ratios
            roe REAL,              -- Return on Equity
            roce REAL,             -- Return on Capital Employed
            operating_margin REAL, -- Operating Profit / Revenue
            net_profit_margin REAL,
            ebitda_margin REAL,

            -- Growth Metrics (YoY = Year over Year)
            sales_growth_yoy REAL,         -- Current year vs last year
            sales_growth_3yr REAL,         -- 3-year CAGR
            profit_growth_yoy REAL,
            profit_growth_3yr REAL,
            eps_growth_yoy REAL,

            -- Financial Health / Debt Ratios
            debt_to_equity REAL,
            current_ratio REAL,
            interest_coverage REAL,

            -- Ownership & Holdings (in %)
            promoter_holding REAL,
            fii_holding REAL,      -- Foreign Institutional Investors
            dii_holding REAL,      -- Domestic Institutional Investors
            public_holding REAL,

            -- Financial Statements Data (in Crores)
            total_revenue REAL,
            operating_expenses REAL,
            total_expenses REAL,
            ebitda REAL,           -- Earnings before interest, taxes, depreciation, amortization
            net_profit REAL,
            total_assets REAL,
            total_liabilities REAL,

            -- Additional Metrics
            book_value REAL,
            eps REAL,              -- Earnings Per Share
            face_value REAL,

            -- Metadata
            exchange TEXT,         -- NSE or BSE
            last_updated TIMESTAMP,
            data_quality_score REAL,  -- 0-1 score indicating completeness of data

            UNIQUE(symbol)
        )
        """)

        # Index for faster querying
        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_sector ON stocks(sector)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_market_cap ON stocks(market_cap)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pe_ratio ON stocks(pe_ratio)
        """)

        cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_last_updated ON stocks(last_updated)
        """)

        self.conn.commit()
        logger.info("Database tables created/verified successfully")

    def insert_stock(self, stock_data: Dict) -> bool:
        """Insert or update stock data"""
        try:
            cursor = self.conn.cursor()

            # Add timestamp
            stock_data['last_updated'] = datetime.now().isoformat()

            # Build dynamic INSERT OR REPLACE query
            columns = ', '.join(stock_data.keys())
            placeholders = ', '.join(['?' for _ in stock_data])

            query = f"""
            INSERT OR REPLACE INTO stocks ({columns})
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
        cursor.execute("SELECT * FROM stocks WHERE symbol = ?", (symbol,))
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
        query = "SELECT * FROM stocks WHERE 1=1"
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

        # ROE filter
        if criteria.get('roe_min'):
            query += " AND roe >= ?"
            params.append(criteria['roe_min'])

        # ROCE filter
        if criteria.get('roce_min'):
            query += " AND roce >= ?"
            params.append(criteria['roce_min'])

        # Debt to Equity filter
        if criteria.get('debt_to_equity_max'):
            query += " AND debt_to_equity <= ?"
            params.append(criteria['debt_to_equity_max'])

        # Sales growth filter
        if criteria.get('sales_growth_yoy_min'):
            query += " AND sales_growth_yoy >= ?"
            params.append(criteria['sales_growth_yoy_min'])

        # Promoter holding filter
        if criteria.get('promoter_holding_min'):
            query += " AND promoter_holding >= ?"
            params.append(criteria['promoter_holding_min'])

        # Operating margin filter
        if criteria.get('operating_margin_min'):
            query += " AND operating_margin >= ?"
            params.append(criteria['operating_margin_min'])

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
        cursor.execute("SELECT symbol FROM stocks ORDER BY symbol")
        return [row[0] for row in cursor.fetchall()]

    def get_stats(self) -> Dict:
        """Get database statistics"""
        cursor = self.conn.cursor()

        stats = {}

        # Total stocks
        cursor.execute("SELECT COUNT(*) FROM stocks")
        stats['total_stocks'] = cursor.fetchone()[0]

        # Stocks by sector
        cursor.execute("""
        SELECT sector, COUNT(*) as count
        FROM stocks
        WHERE sector IS NOT NULL
        GROUP BY sector
        ORDER BY count DESC
        """)
        stats['stocks_by_sector'] = {row[0]: row[1] for row in cursor.fetchall()}

        # Last update time
        cursor.execute("SELECT MAX(last_updated) FROM stocks")
        stats['last_updated'] = cursor.fetchone()[0]

        return stats

    def close(self):
        """Close database connection"""
        self.conn.close()


# Convenience functions
def get_db() -> StockDatabase:
    """Get database instance"""
    return StockDatabase()
