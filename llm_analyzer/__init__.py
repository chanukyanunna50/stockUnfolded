"""
LLM Analyzer Module
Uses Groq to convert natural language queries into structured stock searches
"""

import json
import logging
from typing import Dict, List, Optional
from groq import Groq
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
4. Time period if mentioned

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
  - Tata Motors → TATAMOTORS

- If user asks for "top stocks" in a sector (e.g., "top IT stocks", "best banking stocks"), suggest 3-5 popular stocks:
  - IT/Tech: TCS, INFY, WIPRO, HCLTECH, TECHM
  - Banking: HDFCBANK, ICICIBANK, SBIN, AXISBANK, KOTAKBANK
  - Pharma: SUNPHARMA, DRREDDY, CIPLA, DIVISLAB
  - Auto: MARUTI, TATAMOTORS, M&M, BAJAJ-AUTO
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
    "market_cap_min": 10000
  }},
  "explanation": "Brief explanation of what stocks match this query",
  "error": null
}}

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
        # Popular stocks by sector (sample data)
        # Each sector has multiple aliases to match different query patterns
        sector_stocks = {
            "banking": ["HDFCBANK", "ICICIBANK", "SBIN", "AXISBANK", "KOTAKBANK"],
            "technology": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM"],
            "it": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM"],
            "tech": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM"],
            "information technology": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM"],
            "pharma": ["SUNPHARMA", "DRREDDY", "CIPLA", "DIVISLAB", "AUROPHARMA"],
            "pharmaceutical": ["SUNPHARMA", "DRREDDY", "CIPLA", "DIVISLAB", "AUROPHARMA"],
            "auto": ["MARUTI", "TATAMOTORS", "M&M", "BAJAJ-AUTO", "EICHERMOT"],
            "automobile": ["MARUTI", "TATAMOTORS", "M&M", "BAJAJ-AUTO", "EICHERMOT"],
            "fmcg": ["HINDUNILVR", "ITC", "NESTLEIND", "BRITANNIA", "DABUR"],
            "consumer goods": ["HINDUNILVR", "ITC", "NESTLEIND", "BRITANNIA", "DABUR"],
            "oil": ["RELIANCE", "ONGC", "IOC", "BPCL", "HINDPETRO"],
            "energy": ["RELIANCE", "ONGC", "IOC", "BPCL", "HINDPETRO"],
            "telecom": ["BHARTIARTL", "RJIO", "VODAIDEA"],
            "telecommunications": ["BHARTIARTL", "RJIO", "VODAIDEA"],
            "metal": ["TATASTEEL", "HINDALCO", "JSWSTEEL", "VEDL", "NATIONALUM"],
            "steel": ["TATASTEEL", "JSWSTEEL", "SAIL", "JINDALSTEL"],
            "cement": ["ULTRACEMCO", "GRASIM", "ACC", "SHREECEM", "AMBUJACEM"],
            "finance": ["HDFCBANK", "ICICIBANK", "BAJFINANCE", "SBIN", "KOTAKBANK"],
        }

        sector = criteria.get("sector", "").lower().strip()

        # Direct match
        if sector in sector_stocks:
            return sector_stocks[sector][:5]  # Return top 5

        # Partial match
        for key, symbols in sector_stocks.items():
            if key in sector or sector in key:
                return symbols[:5]

        # Default: return popular stocks
        return ["RELIANCE", "TCS", "HDFCBANK", "INFY", "HINDUNILVR"]


# Convenience function
def parse_natural_language_query(query: str) -> Dict:
    """Quick function to parse a natural language query"""
    analyzer = QueryAnalyzer()
    return analyzer.parse_query(query)
