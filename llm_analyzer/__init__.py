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
        Screen stocks based on criteria using live Yahoo Finance data

        Args:
            criteria: Dict with sector, pe_ratio_max, market_cap_min, dividend_yield_min, sort_by

        Returns:
            Tuple of (list of stock dicts with data, error message if any)
        """
        sector = (criteria.get("sector") or "").lower().strip()
        pe_max = criteria.get("criteria", {}).get("pe_ratio_max")
        market_cap_min = criteria.get("criteria", {}).get("market_cap_min", 0)
        market_cap_max = criteria.get("criteria", {}).get("market_cap_max")
        dividend_min = criteria.get("criteria", {}).get("dividend_yield_min", 0)
        sort_by = criteria.get("sort_by", "market_cap")  # market_cap, pe_ratio, dividend_yield

        # Get stock symbols for this sector (or all popular stocks if no sector)
        symbols = self.suggest_stocks(criteria) if sector else ["RELIANCE", "TCS", "HDFCBANK", "INFY", "HINDUNILVR", "SBIN", "ICICIBANK", "BHARTIARTL", "ITC", "KOTAKBANK", "LT", "AXISBANK", "MARUTI", "SUNPHARMA", "M&M", "BAJFINANCE", "WIPRO", "HCLTECH", "ULTRACEMCO", "TITAN"]

        if not symbols:
            return [], "No stocks found for this sector"

        logger.info(f"Screening {len(symbols)} stocks with criteria: Sector={sector or 'All'}, PE<{pe_max}, MCap {market_cap_min}-{market_cap_max or 'inf'}, Div>{dividend_min}")

        results = []
        failed_stocks = []

        for symbol in symbols:
            try:
                # Add .NS suffix for NSE stocks
                ticker_symbol = f"{symbol}.NS" if not symbol.endswith(('.NS', '.BO')) else symbol
                stock = yf.Ticker(ticker_symbol)

                # Try to get basic price data first to verify stock exists
                hist = stock.history(period='1d')
                if hist.empty:
                    logger.warning(f"No data available for {symbol} on Yahoo Finance")
                    failed_stocks.append(symbol)
                    continue

                info = stock.info
                current_price = hist['Close'].iloc[-1] if not hist.empty else 0

                # Extract key metrics
                market_cap = info.get('marketCap', 0)
                pe_ratio = info.get('trailingPE') or info.get('forwardPE', 0)
                dividend_yield = info.get('dividendYield', 0)
                company_name = info.get('longName', info.get('shortName', symbol))

                # Skip if we don't have minimum required data
                if not current_price and not market_cap:
                    logger.warning(f"Insufficient data for {symbol}")
                    failed_stocks.append(symbol)
                    continue

                # Apply filters
                if pe_max and pe_ratio and pe_ratio > pe_max:
                    continue
                if market_cap_min and market_cap < market_cap_min:
                    continue
                if market_cap_max and market_cap > market_cap_max * 10000000:  # Convert crores to actual value
                    continue
                if dividend_min and dividend_yield < dividend_min:
                    continue

                results.append({
                    'symbol': symbol,
                    'company_name': company_name,
                    'market_cap': market_cap,
                    'pe_ratio': pe_ratio if pe_ratio else 0,
                    'dividend_yield': dividend_yield,
                    'current_price': current_price,
                })

            except Exception as e:
                logger.warning(f"Failed to fetch data for {symbol}: {e}")
                failed_stocks.append(symbol)
                continue

        # Sort results
        if sort_by == "market_cap":
            results.sort(key=lambda x: x['market_cap'], reverse=True)
        elif sort_by == "pe_ratio":
            results.sort(key=lambda x: x['pe_ratio'] if x['pe_ratio'] else float('inf'))
        elif sort_by == "dividend_yield":
            results.sort(key=lambda x: x['dividend_yield'], reverse=True)

        logger.info(f"Screening complete: {len(results)} stocks match criteria, {len(failed_stocks)} failed")

        # Return error message if some stocks failed
        error_msg = None
        if failed_stocks and len(failed_stocks) < len(symbols):
            error_msg = f"⚠️ Could not fetch data for: {', '.join(failed_stocks[:5])}{'...' if len(failed_stocks) > 5 else ''} (Yahoo Finance limitation)"
        elif not results:
            error_msg = "No stocks with valid data found. Yahoo Finance may not have coverage for these stocks."

        return results, error_msg


# Convenience function
def parse_natural_language_query(query: str) -> Dict:
    """Quick function to parse a natural language query"""
    analyzer = QueryAnalyzer()
    return analyzer.parse_query(query)
