"""
Data Ingestion Module
Fetches financial data from Yahoo Finance using yfinance
"""

import yfinance as yf
import pandas as pd
import logging
from typing import Optional, Dict, List
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StockDataFetcher:
    """Fetch stock data from Yahoo Finance"""

    @staticmethod
    def normalize_symbol(symbol: str, exchange: str = "NS") -> str:
        """
        Normalize stock symbol for Yahoo Finance

        Args:
            symbol: Stock symbol (e.g., "RELIANCE")
            exchange: Exchange code ("NS" for NSE, "BO" for BSE)

        Returns:
            Normalized symbol (e.g., "RELIANCE.NS")
        """
        symbol = symbol.upper().strip()
        if not symbol.endswith(('.NS', '.BO')):
            symbol = f"{symbol}.{exchange}"
        return symbol

    def get_stock_info(self, symbol: str) -> Optional[Dict]:
        """
        Get basic stock information

        Returns:
            Dictionary with stock info or None if not found
        """
        try:
            symbol = self.normalize_symbol(symbol)
            stock = yf.Ticker(symbol)
            info = stock.info

            if not info or 'symbol' not in info:
                logger.error(f"No data found for {symbol}")
                return None

            return {
                'symbol': symbol,
                'company_name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('forwardPE', 0),
                'book_value': info.get('bookValue', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'current_price': info.get('currentPrice', 0),
                '52week_high': info.get('fiftyTwoWeekHigh', 0),
                '52week_low': info.get('fiftyTwoWeekLow', 0),
            }

        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {e}")
            return None

    def get_financials(self, symbol: str, period: str = "annual") -> Optional[pd.DataFrame]:
        """
        Get financial statements

        Args:
            symbol: Stock symbol
            period: "annual" or "quarterly"

        Returns:
            DataFrame with financial data
        """
        try:
            symbol = self.normalize_symbol(symbol)
            stock = yf.Ticker(symbol)

            if period == "annual":
                financials = stock.financials
            else:
                financials = stock.quarterly_financials

            if financials is None or financials.empty:
                logger.warning(f"No financial data for {symbol}")
                return None

            return financials

        except Exception as e:
            logger.error(f"Error fetching financials for {symbol}: {e}")
            return None

    def get_balance_sheet(self, symbol: str, period: str = "annual") -> Optional[pd.DataFrame]:
        """Get balance sheet"""
        try:
            symbol = self.normalize_symbol(symbol)
            stock = yf.Ticker(symbol)

            if period == "annual":
                bs = stock.balance_sheet
            else:
                bs = stock.quarterly_balance_sheet

            return bs

        except Exception as e:
            logger.error(f"Error fetching balance sheet for {symbol}: {e}")
            return None

    def get_cash_flow(self, symbol: str, period: str = "annual") -> Optional[pd.DataFrame]:
        """Get cash flow statement"""
        try:
            symbol = self.normalize_symbol(symbol)
            stock = yf.Ticker(symbol)

            if period == "annual":
                cf = stock.cashflow
            else:
                cf = stock.quarterly_cashflow

            return cf

        except Exception as e:
            logger.error(f"Error fetching cash flow for {symbol}: {e}")
            return None

    def calculate_key_ratios(self, symbol: str) -> Optional[Dict]:
        """
        Calculate key financial ratios

        Returns:
            Dictionary with calculated ratios
        """
        try:
            balance_sheet = self.get_balance_sheet(symbol)
            financials = self.get_financials(symbol)

            if balance_sheet is None or financials is None:
                return None

            ratios = {}

            # Get the latest year data
            if not balance_sheet.empty and not financials.empty:
                latest_bs = balance_sheet.iloc[:, 0]
                latest_fin = financials.iloc[:, 0]

                # Current Ratio
                if 'Current Assets' in latest_bs and 'Current Liabilities' in latest_bs:
                    current_assets = latest_bs.get('Current Assets', 0)
                    current_liabilities = latest_bs.get('Current Liabilities', 1)
                    ratios['current_ratio'] = current_assets / current_liabilities if current_liabilities != 0 else 0

                # Debt to Equity
                if 'Total Debt' in latest_bs and 'Total Stockholder Equity' in latest_bs:
                    total_debt = latest_bs.get('Total Debt', 0)
                    equity = latest_bs.get('Total Stockholder Equity', 1)
                    ratios['debt_to_equity'] = total_debt / equity if equity != 0 else 0

                # Profit Margin
                if 'Net Income' in latest_fin and 'Total Revenue' in latest_fin:
                    net_income = latest_fin.get('Net Income', 0)
                    revenue = latest_fin.get('Total Revenue', 1)
                    ratios['profit_margin'] = (net_income / revenue * 100) if revenue != 0 else 0

            return ratios

        except Exception as e:
            logger.error(f"Error calculating ratios for {symbol}: {e}")
            return None

    def get_historical_prices(self, symbol: str, period: str = "1y") -> Optional[pd.DataFrame]:
        """
        Get historical price data

        Args:
            symbol: Stock symbol
            period: Time period ("1mo", "3mo", "6mo", "1y", "2y", "5y", "max")

        Returns:
            DataFrame with OHLCV data
        """
        try:
            symbol = self.normalize_symbol(symbol)
            stock = yf.Ticker(symbol)
            hist = stock.history(period=period)

            return hist

        except Exception as e:
            logger.error(f"Error fetching historical prices for {symbol}: {e}")
            return None


# Convenience functions
def get_stock_data(symbol: str) -> Optional[Dict]:
    """Quick function to get basic stock data"""
    fetcher = StockDataFetcher()
    return fetcher.get_stock_info(symbol)


def get_financial_summary(symbol: str) -> Dict:
    """Get comprehensive financial summary"""
    fetcher = StockDataFetcher()

    return {
        'info': fetcher.get_stock_info(symbol),
        'ratios': fetcher.calculate_key_ratios(symbol),
        'financials': fetcher.get_financials(symbol),
        'balance_sheet': fetcher.get_balance_sheet(symbol),
        'cash_flow': fetcher.get_cash_flow(symbol),
    }
