# Query Logging System

## Overview

StockUnfolded now automatically logs **every query** you make, including:
- ✅ Your natural language query
- ✅ Groq's interpretation (parsed JSON)
- ✅ Database filters applied
- ✅ Number of results
- ✅ Execution time
- ✅ Any errors encountered

This helps you understand how your queries are being interpreted and track your analysis history.

## Storage Location

All queries are stored in a SQLite database:
```
/Users/chanukyanunna/projects/StockUnfolded/cache/query_logs.db
```

## What Gets Logged

Each query stores:

| Field | Description | Example |
|-------|-------------|---------|
| `timestamp` | When the query was made | 2025-02-17 14:30:45 |
| `user_query` | Your original query | "show me IT stocks with good ROE" |
| `groq_response` | Full JSON from Groq LLM | {"symbols": ["TCS", "INFY"], ...} |
| `parsed_sector` | Extracted sector | "Technology" |
| `parsed_criteria` | Extracted filters | {"roe_min": 15, "pe_max": 20} |
| `database_query_description` | Human-readable query | "Sector=technology AND ROE>15" |
| `database_filters` | Actual filters used | {"sector": "technology", "roe_min": 15} |
| `results_count` | Number of stocks found | 12 |
| `execution_time_ms` | How long it took | 523.45ms |
| `error_message` | Any errors | null or error text |

## Viewing Query Logs

### Command Line Tool

Use the `view_query_logs.py` script:

```bash
# Show last 10 queries
python3 scripts/view_query_logs.py

# Show last 20 queries
python3 scripts/view_query_logs.py --recent 20

# Show statistics
python3 scripts/view_query_logs.py --stats

# Search for specific queries
python3 scripts/view_query_logs.py --search "banking"

# Show all queries
python3 scripts/view_query_logs.py --all

# Export to JSON
python3 scripts/view_query_logs.py --export json

# Export to CSV
python3 scripts/view_query_logs.py --export csv

# Combine options
python3 scripts/view_query_logs.py --stats --export json
```

### Example Output

```
================================================================================
  Recent 5 Queries
================================================================================

[1] ────────────────────────────────────────────────────────────────────────
🕐 Timestamp: 2025-02-17 14:30:45
👤 User Query: show me IT stocks with market cap more than 1 lakh crore

🤖 Groq Interpretation:
   Symbols: ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM']
   Sector: IT
   Criteria: {
      "pe_ratio_max": null,
      "market_cap_min": 100000
   }
   Explanation: Top IT stocks with market cap more than 1 lakh crore

💾 Database Query: Sector=technology AND Market Cap > ₹100,000 Cr

📊 Results: 2 stocks
⏱️  Execution Time: 523.45ms

[2] ────────────────────────────────────────────────────────────────────────
...
```

### Statistics Example

```
================================================================================
  Query Statistics
================================================================================

📈 Total Queries: 45
✅ Success Rate: 93.3%
❌ Failed Queries: 3
⏱️  Avg Execution Time: 487.23ms

🏢 Top Sectors Queried:
   • Technology: 15 queries
   • Financial: 12 queries
   • Healthcare: 8 queries
   • Consumer: 6 queries
   • Energy: 4 queries

📅 Recent Activity (Last 7 Days):
   • 2025-02-17: 12 queries
   • 2025-02-16: 8 queries
   • 2025-02-15: 15 queries
   • 2025-02-14: 10 queries
```

## Use Cases

### 1. Debug Query Issues
If a query doesn't work as expected, view the logs to see:
- How Groq interpreted your query
- What filters were applied
- Why no results were returned

```bash
python3 scripts/view_query_logs.py --recent 1
```

### 2. Track Your Analysis History
Review your past queries to remember what you searched for:

```bash
python3 scripts/view_query_logs.py --search "banking"
```

### 3. Improve Query Patterns
See which queries work best and refine your terminology:

```bash
python3 scripts/view_query_logs.py --stats
```

### 4. Export for Analysis
Export all queries to analyze patterns in Excel/Google Sheets:

```bash
python3 scripts/view_query_logs.py --export csv
```

## Privacy

- All logs are stored **locally** on your machine
- No data is sent to any external service (except Groq for query parsing)
- You can delete the database file anytime to clear history:
  ```bash
  rm cache/query_logs.db
  ```

## Integration with Field Mappings

Query logs work together with [field_mappings.txt](field_mappings.txt):

1. You add your terminology to field_mappings.txt
2. You make a query using your terms
3. Groq uses field_mappings to understand your query
4. The query log shows how your terms were mapped

This helps you improve your field mappings based on what works!

## Automatic Logging

Logging happens automatically - no configuration needed:
- ✅ Every query in the Streamlit app is logged
- ✅ Timing information is captured
- ✅ Results and errors are recorded
- ✅ Zero performance impact

## Database Schema

The query logs table structure:

```sql
CREATE TABLE query_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_query TEXT NOT NULL,
    groq_response TEXT,
    parsed_symbols TEXT,
    parsed_sector TEXT,
    parsed_criteria TEXT,
    database_query_description TEXT,
    database_filters TEXT,
    results_count INTEGER,
    execution_time_ms REAL,
    error_message TEXT,
    session_id TEXT
);
```

## Future Enhancements

Potential additions (not yet implemented):
- [ ] Query suggestions based on history
- [ ] Query performance analytics
- [ ] Most successful query patterns
- [ ] Session-based grouping
- [ ] Query comparison tool
- [ ] ML-based query improvement suggestions

## Troubleshooting

**Q: Query logs not appearing?**
- Check if `cache/query_logs.db` exists
- Ensure the script has write permissions to `cache/` directory

**Q: How to clear old logs?**
```bash
rm cache/query_logs.db
# New database will be created automatically on next query
```

**Q: How much space do logs use?**
- Each query: ~1-2 KB
- 1000 queries: ~1-2 MB
- Very lightweight!

## Examples

### View Today's Queries
```bash
python3 scripts/view_query_logs.py --recent 100 | grep "2025-02-17"
```

### Find Failed Queries
```bash
python3 scripts/view_query_logs.py --export json
# Then search the JSON file for "error_message": not null
```

### Compare Query Performance
```bash
python3 scripts/view_query_logs.py --stats
# Look at avg_execution_time_ms
```

---

**🎯 Pro Tip:** Review your query logs weekly to see patterns in what you search for. This helps you:
1. Customize field_mappings.txt better
2. Build shortcuts for common queries
3. Understand which sectors you analyze most
4. Spot queries that always fail (and fix them!)
