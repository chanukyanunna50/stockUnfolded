"""
LLM Analyzer Module
Uses Groq to convert natural language queries into structured stock searches
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from groq import Groq
import yfinance as yf
import config
from database import StockDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QueryAnalyzer:
    """Analyze natural language queries and convert to structured searches"""

    def __init__(self):
        if not config.is_llm_configured():
            logger.warning("Groq API key not configured. LLM features will be disabled.")
            self.client = None
        else:
            self.client = Groq(api_key=config.GROQ_API_KEY)

    def is_available(self) -> bool:
        """Check if LLM analyzer is available"""
        return self.client is not None

    def parse_query(self, user_query: str) -> Dict:
        """
        Parse natural language query into structured search parameters

        Args:
            user_query: Natural language query (e.g., "show me tech stocks with good PE ratio")

        Returns:
            Dictionary with search parameters:
            {
                "symbols": ["TCS", "INFY"],  # Stock symbols to search
                "sector": "Technology",       # Sector filter
                "criteria": {...},            # Numerical criteria
                "explanation": "...",         # What the query means
                "error": None                 # Error message if any
            }
        """
        if not self.is_available():
            return {
                "symbols": [],
                "error": "LLM not configured. Please add GROQ_API_KEY to .env file"
            }

        try:
            prompt = f"""You are a stock market analyst assistant. Parse the following natural language query about Indian stocks (NSE/BSE) into a structured JSON response.

User Query: "{user_query}"

Extract:
1. Stock symbols if mentioned (e.g., "TCS", "RELIANCE", "INFY")
2. Sector/industry if mentioned (e.g., "banking", "tech", "IT", "pharma")
3. Criteria like PE ratio, dividend yield, market cap
4. Sort preference (e.g., "by market cap", "good PE", "high dividend")
5. Time period if mentioned

IMPORTANT:
- If the user mentions a company NAME, convert it to its NSE SYMBOL:
  - Reliance → RELIANCE
  - TCS/Tata Consultancy → TCS
  - Infosys → INFY
  - HDFC Bank → HDFCBANK
  - ICICI Bank → ICICIBANK
  - Wipro → WIPRO
  - HCL Tech → HCLTECH
  - Maruti → MARUTI
  - Mahindra → M&M

- If user asks for "top stocks" in a sector (e.g., "top IT stocks", "best banking stocks"), suggest 3-5 popular stocks:
  - IT/Tech: TCS, INFY, WIPRO, HCLTECH, TECHM
  - Banking: HDFCBANK, ICICIBANK, SBIN, AXISBANK, KOTAKBANK
  - Pharma: SUNPHARMA, DRREDDY, CIPLA, DIVISLAB
  - Auto: MARUTI, M&M, BAJAJ-AUTO, EICHERMOT
  - FMCG: HINDUNILVR, ITC, NESTLEIND, BRITANNIA

- If you cannot determine specific symbols AND no sector is mentioned, leave the symbols array empty
- If the query is unclear or too vague, explain why in the "error" field

Return ONLY valid JSON in this exact format:
{{
  "symbols": ["SYMBOL1", "SYMBOL2"],
  "sector": "sector name or null",
  "criteria": {{
    "pe_ratio_max": 20,
    "dividend_yield_min": 2.0,
    "market_cap_min": 10000,
    "market_cap_max": 50000
  }},
  "sort_by": "market_cap",
  "explanation": "Brief explanation of what stocks match this query",
  "error": null
}}

IMPORTANT for sort_by:
- If query mentions "by market cap", "largest", "biggest" → "market_cap"
- If query mentions "good PE", "low PE", "PE ratio" → "pe_ratio"
- If query mentions "high dividend", "dividend yield" → "dividend_yield"
- Default to "market_cap" if not specified

If you cannot understand the query or it's not related to stocks, return:
{{
  "symbols": [],
  "error": "Clear explanation of why the query cannot be processed",
  "explanation": "What was unclear or missing"
}}"""

            response = self.client.chat.completions.create(
                model=config.GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a stock market analyst. Parse queries and return ONLY valid JSON. No other text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=500
            )

            # Parse response
            response_text = response.choices[0].message.content.strip()

            # Clean markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            elif response_text.startswith("```"):
                response_text = response_text.replace("```", "").strip()

            result = json.loads(response_text)

            logger.info(f"Parsed query: {user_query} -> {result}")
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return {
                "symbols": [],
                "error": f"Failed to parse LLM response. Response was: {response_text[:200]}",
                "explanation": "The AI response was not in the expected format"
            }
        except Exception as e:
            logger.error(f"Error parsing query: {e}")
            return {
                "symbols": [],
                "error": f"Error: {str(e)}",
                "explanation": "An error occurred while processing your query"
            }

    def suggest_stocks(self, criteria: Dict) -> List[str]:
        """
        Suggest stock symbols based on criteria

        This is a simple implementation. In production, you'd query a database
        of all NSE stocks and filter by criteria.
        """
        # Comprehensive stocks by sector
        # Each sector has multiple aliases to match different query patterns
        sector_stocks = {
            "banking": ["HDFCBANK", "ICICIBANK", "SBIN", "AXISBANK", "KOTAKBANK", "INDUSINDBK", "BANKBARODA", "PNB", "IDFCFIRSTB", "FEDERALBNK", "AUBANK", "BANDHANBNK"],
            "technology": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM", "LTI", "LTTS", "COFORGE", "MINDTREE", "MPHASIS", "PERSISTENT", "CYIENT"],
            "it": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM", "LTI", "LTTS", "COFORGE", "MINDTREE", "MPHASIS", "PERSISTENT", "CYIENT"],
            "tech": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM", "LTI", "LTTS", "COFORGE", "MINDTREE", "MPHASIS", "PERSISTENT", "CYIENT"],
            "information technology": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM", "LTI", "LTTS", "COFORGE", "MINDTREE", "MPHASIS", "PERSISTENT", "CYIENT"],
            "pharma": ["SUNPHARMA", "DRREDDY", "CIPLA", "DIVISLAB", "AUROPHARMA", "LUPIN", "BIOCON", "TORNTPHARM", "ALKEM", "IPCALAB", "LALPATHLAB", "SYNGENE"],
            "pharmaceutical": ["SUNPHARMA", "DRREDDY", "CIPLA", "DIVISLAB", "AUROPHARMA", "LUPIN", "BIOCON", "TORNTPHARM", "ALKEM", "IPCALAB", "LALPATHLAB", "SYNGENE"],
            "auto": ["MARUTI", "M&M", "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO", "TVSMOTOR", "ASHOKLEY", "ESCORTS", "MOTHERSON", "BOSCHLTD", "BALKRISIND"],
            "automobile": ["MARUTI", "M&M", "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO", "TVSMOTOR", "ASHOKLEY", "ESCORTS", "MOTHERSON", "BOSCHLTD", "BALKRISIND"],
            "fmcg": ["HINDUNILVR", "ITC", "NESTLEIND", "BRITANNIA", "DABUR", "GODREJCP", "MARICO", "COLPAL", "TATACONSUM", "EMAMILTD", "VBL", "RADICO"],
            "consumer goods": ["HINDUNILVR", "ITC", "NESTLEIND", "BRITANNIA", "DABUR", "GODREJCP", "MARICO", "COLPAL", "TATACONSUM", "EMAMILTD", "VBL", "RADICO"],
            "food": ["NESTLEIND", "BRITANNIA", "TATACONSUM", "GODREJCP", "DABUR", "MARICO", "ITC", "VBL", "VARUN", "JUBLFOOD"],
            "oil": ["RELIANCE", "ONGC", "IOC", "BPCL", "HINDPETRO", "GAIL", "PETRONET", "OIL", "MGL"],
            "energy": ["RELIANCE", "ONGC", "IOC", "BPCL", "HINDPETRO", "GAIL", "PETRONET", "OIL", "MGL", "POWERGRID", "NTPC", "COALINDIA"],
            "telecom": ["BHARTIARTL", "INDUSINDBK"],
            "telecommunications": ["BHARTIARTL", "INDUSINDBK"],
            "metal": ["TATASTEEL", "HINDALCO", "JSWSTEEL", "VEDL", "NATIONALUM", "HINDZINC", "NMDC", "SAIL", "JINDALSTEL", "COALINDIA"],
            "steel": ["TATASTEEL", "JSWSTEEL", "SAIL", "JINDALSTEL", "HINDALCO"],
            "cement": ["ULTRACEMCO", "GRASIM", "ACC", "SHREECEM", "AMBUJACEM", "DALMIACEM", "JKCEMENT", "RAMCOCEM", "INDIACEM"],
            "finance": ["HDFCBANK", "ICICIBANK", "BAJFINANCE", "SBIN", "KOTAKBANK", "AXISBANK", "INDUSINDBK", "BAJAJFINSV", "SBILIFE", "HDFCLIFE", "ICICIGI", "ICICIPRULI"],
            "realty": ["DLF", "OBEROIRLTY", "GODREJPROP", "BRIGADE", "PRESTIGE", "PHOENIXLTD", "SOBHA"],
            "real estate": ["DLF", "OBEROIRLTY", "GODREJPROP", "BRIGADE", "PRESTIGE", "PHOENIXLTD", "SOBHA"],
            "infrastructure": ["LT", "ADANIPORTS", "AARTI", "GMRINFRA", "IRB", "JKLAKSHMI"],
        }

        sector = criteria.get("sector", "").lower().strip()

        # Direct match
        if sector in sector_stocks:
            return sector_stocks[sector]  # Return all stocks in sector

        # Partial match
        for key, symbols in sector_stocks.items():
            if key in sector or sector in key:
                return symbols  # Return all matching stocks

        # Default: return popular stocks
        return ["RELIANCE", "TCS", "HDFCBANK", "INFY", "HINDUNILVR"]

    def screen_stocks(self, criteria: Dict) -> Tuple[List[Dict], str]:
        """
        Screen stocks based on criteria using cached database

        Args:
            criteria: Dict with sector, pe_ratio_max, market_cap_min, dividend_yield_min, sort_by

        Returns:
            Tuple of (list of stock dicts with data, error message if any)
        """
        sector = (criteria.get("sector") or "").lower().strip()

        # Map common sector abbreviations to full names (Yahoo Finance format)
        sector_mapping = {
            "it": "technology",
            "tech": "technology",
            "information technology": "technology",
            "banking": "financial",
            "banks": "financial",
            "finance": "financial",
            "pharma": "healthcare",
            "pharmaceutical": "healthcare",
            "fmcg": "consumer",
            "consumer goods": "consumer",
            "auto": "consumer cyclical",
            "automobile": "consumer cyclical",
        }

        # Normalize sector
        if sector and sector in sector_mapping:
            sector = sector_mapping[sector]
            logger.info(f"Mapped sector to: {sector}")

        pe_max = criteria.get("criteria", {}).get("pe_ratio_max")
        market_cap_min = criteria.get("criteria", {}).get("market_cap_min", 0)
        market_cap_max = criteria.get("criteria", {}).get("market_cap_max")
        dividend_min = criteria.get("criteria", {}).get("dividend_yield_min", 0)
        sort_by = criteria.get("sort_by", "market_cap")  # market_cap, pe_ratio, dividend_yield

        logger.info(f"Screening database with criteria: Sector={sector or 'All'}, PE<{pe_max}, MCap {market_cap_min}-{market_cap_max or 'inf'}, Div>{dividend_min}")

        # Query database instead of live yfinance
        db = StockDatabase()

        try:
            # Build search criteria for database
            search_criteria = {
                'sector': sector if sector else None,
                'pe_ratio_max': pe_max,
                'market_cap_min': market_cap_min,
                'market_cap_max': market_cap_max,
                'dividend_yield_min': dividend_min,
                'sort_by': sort_by,
                'sort_order': 'DESC' if sort_by == 'market_cap' or sort_by == 'dividend_yield' else 'ASC',
                'limit': 100
            }

            # Query database
            results = db.search_stocks(search_criteria)

            # Convert to display format (market cap to crores, dividend to percentage)
            formatted_results = []
            for stock in results:
                formatted_results.append({
                    'symbol': stock['symbol'],
                    'company_name': stock['company_name'],
                    'market_cap': stock['market_cap'] or 0,
                    'pe_ratio': stock['pe_ratio'] or 0,
                    'dividend_yield': stock['dividend_yield'] or 0,
                    'current_price': stock['current_price'] or 0,
                })

            db.close()

            logger.info(f"Screening complete: {len(formatted_results)} stocks found in database")

            # Generate appropriate error/warning messages
            error_msg = None
            if not formatted_results:
                db_stats = StockDatabase().get_stats()
                total_stocks = db_stats['total_stocks']
                if total_stocks == 0:
                    error_msg = "⚠️ Database is empty. Please run 'python3 scripts/fetch_stock_data.py' to populate data."
                else:
                    error_msg = f"No stocks match your criteria. Database has {total_stocks} stocks. Try broader filters."

            return formatted_results, error_msg

        except Exception as e:
            logger.error(f"Error querying database: {e}")
            db.close()
            return [], f"Database error: {str(e)}"


# Convenience function
def parse_natural_language_query(query: str) -> Dict:
    """Quick function to parse a natural language query"""
    analyzer = QueryAnalyzer()
    return analyzer.parse_query(query)
