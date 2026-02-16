"""Configuration module for StockUnfolded"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM Configuration
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
GROQ_MODEL = os.getenv('GROQ_MODEL', 'llama-3.3-70b-versatile')

# Database
CACHE_DB = os.getenv('CACHE_DB', 'cache/stocks.db')

# API Settings
RATE_LIMIT_DELAY = float(os.getenv('RATE_LIMIT_DELAY', '1.0'))

def is_llm_configured():
    """Check if LLM is configured"""
    return bool(GROQ_API_KEY)
