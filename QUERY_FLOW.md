# Natural Language Query Processing Flow

## Example Query: "show me IT stocks with PE less than 20"

### Step 1: User Input (Streamlit App)
**File:** `app.py`
```
User types: "show me IT stocks with PE less than 20"
                ↓
        Streamlit text input
                ↓
    QueryAnalyzer.parse_query()
```

### Step 2: LLM Analysis (Groq API)
**File:** `llm_analyzer/__init__.py`
**Function:** `parse_query(user_query)`

```
Natural Language → Groq LLM (llama-3.3-70b-versatile) → Structured JSON
```

**What happens:**
- Sends query to Groq with detailed prompt
- LLM extracts:
  - Stock symbols (if mentioned)
  - Sector (IT, Banking, etc.)
  - Criteria (PE ratio, market cap, etc.)
  - Sort preferences

**Output Example:**
```json
{
  "symbols": ["TCS", "INFY", "WIPRO", "HCLTECH"],
  "sector": "IT",
  "criteria": {
    "pe_ratio_max": 20
  },
  "sort_by": "market_cap",
  "explanation": "IT stocks with P/E ratio less than 20"
}
```

### Step 3: Sector Mapping
**File:** `llm_analyzer/__init__.py`
**Function:** `screen_stocks(criteria)`

```
User says "IT" → Maps to "Technology" (Yahoo Finance format)

Sector Mapping:
- IT/Tech → Technology
- Banking/Finance → Financial Services
- Pharma → Healthcare
```

### Step 4: Database Query
**File:** `database/__init__.py`
**Function:** `search_stocks(search_criteria)`

**Builds SQL Query:**
```sql
SELECT * FROM stocks_enhanced 
WHERE 
  LOWER(sector) LIKE '%technology%'
  AND pe_ratio <= 20 
  AND pe_ratio > 0
ORDER BY market_cap DESC
LIMIT 100
```

**Executes against SQLite database with 2,248 stocks**

### Step 5: Results Formatting
**File:** `llm_analyzer/__init__.py`

**Formats data:**
```python
{
  'symbol': 'TCS',
  'company_name': 'Tata Consultancy Services',
  'market_cap': 979272 (crores),
  'pe_ratio': 20.52,
  'dividend_yield': 0.0138,
  'current_price': 3395.50
}
```

### Step 6: Display Results
**File:** `app.py`

**Shows in Streamlit:**
- Table with matching stocks
- Formatted numbers (crores, percentages)
- Sortable columns
- Download options

---

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ 1. USER INPUT                                               │
│    "show me IT stocks with PE less than 20"                 │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. GROQ LLM PARSING (llm_analyzer/__init__.py)             │
│    - Natural language → Structured JSON                     │
│    - Extracts: sector, criteria, sort preferences           │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. SECTOR MAPPING                                           │
│    - "IT" → "Technology"                                    │
│    - "Banking" → "Financial Services"                       │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. DATABASE QUERY (database/__init__.py)                   │
│    - Builds SQL with filters                                │
│    - Queries SQLite (2,248 stocks, 129 fields)              │
│    - Query time: milliseconds                               │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. RESULTS FORMATTING                                       │
│    - Market cap to crores                                   │
│    - Dividend to percentage                                 │
│    - Sort by market cap                                     │
└────────────────────┬────────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. STREAMLIT DISPLAY (app.py)                              │
│    - Show results table                                     │
│    - Interactive sorting/filtering                          │
│    - Download as CSV                                        │
└─────────────────────────────────────────────────────────────┘
```

## Key Components

### 1. QueryAnalyzer (`llm_analyzer/__init__.py`)
- Uses Groq API (llama-3.3-70b-versatile)
- Parses natural language to structured queries
- Handles sector mapping

### 2. StockDatabase (`database/__init__.py`)
- SQLite with 2,248 stocks
- 129 fields per stock
- Fast indexed queries

### 3. Streamlit App (`app.py`)
- User interface
- Query input
- Results display

## Example Queries and Processing

### Query 1: "top IT stocks with good dividend"
```json
{
  "sector": "IT" → "Technology",
  "criteria": {"dividend_yield_min": 0.02},
  "sort_by": "market_cap"
}
→ SQL: WHERE sector LIKE '%technology%' AND dividend_yield >= 0.02
→ Results: TCS, INFY, WIPRO sorted by market cap
```

### Query 2: "banking stocks with ROE above 15%"
```json
{
  "sector": "Banking" → "Financial Services",
  "criteria": {"roe_min": 0.15},
  "sort_by": "market_cap"
}
→ SQL: WHERE sector LIKE '%financial%' AND roe >= 0.15
→ Results: HDFCBANK, ICICIBANK, AXISBANK
```

### Query 3: "small cap pharma stocks under 50 PE"
```json
{
  "sector": "Pharma" → "Healthcare",
  "criteria": {
    "pe_ratio_max": 50,
    "market_cap_max": 10000
  }
}
→ SQL: WHERE sector LIKE '%healthcare%' 
       AND pe_ratio <= 50 
       AND market_cap <= 100000000000
→ Results: Small-cap pharma companies
```

## Performance

- **LLM Parsing:** ~500ms (Groq API)
- **Database Query:** <10ms (SQLite)
- **Total Response:** ~500ms

**Much faster than:**
- Live Yahoo Finance API: 40+ seconds
- Manual search: minutes

