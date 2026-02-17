#!/usr/bin/env python3
"""
Test quality screen query WITHOUT ROCE (since ROCE data is missing)
"""
from llm_analyzer import QueryAnalyzer
from database import StockDatabase
import json

analyzer = QueryAnalyzer()

# Test 1: Without ROCE
print('='*80)
print('TEST 1: Query WITHOUT ROCE (since ROCE data is missing)')
print('='*80)

query = "stocks with market cap less than 50000 crore, promoter holding more than 50 percent, ROE at least 15 percent, debt to equity less than 0.5"

result = analyzer.parse_query(query)
print('\nLLM Extracted Criteria:')
print(json.dumps(result, indent=2))

stocks, error = analyzer.screen_stocks(result, query)
print(f'\nResults: {len(stocks)} stocks found')
if error:
    print(f'Error: {error}')

if stocks:
    print(f'\nTop 20 stocks:')
    print(f'{"Symbol":<15} {"Company":<35} {"MCap":<10} {"ROE%":<7} {"Prom%":<7} {"D/E":<7} {"OpMgn%":<8}')
    print('-' * 105)
    for stock in stocks[:20]:
        symbol = stock['symbol']
        name = stock['company_name'][:33]
        mcap = f"{stock['market_cap']/10000000:.0f}Cr"
        roe = stock['roe']*100 if stock['roe'] else 0
        prom = stock['held_percent_insiders']*100 if stock['held_percent_insiders'] else 0
        debt = stock['debt_to_equity'] if stock['debt_to_equity'] else 0
        opmgn = stock['operating_margins']*100 if stock['operating_margins'] else 0
        print(f'{symbol:<15} {name:<35} {mcap:<10} {roe:<7.1f} {prom:<7.1f} {debt:<7.2f} {opmgn:<8.1f}')

# Check Google's stocks
print(f'\n{"="*80}')
print('CHECKING GOOGLE\'S SUGGESTED STOCKS:')
print('='*80)

google_stocks = {
    'KSOLVES': 'Ksolves India',
    'GILLETTE': 'Gillette India',
    'SWARAJENG': 'Swaraj Engines',
    'VINATIORGAN': 'Vinati Organics',
    'MAYURUNIQ': 'Mayur Uniquoters'
}

db = StockDatabase()

for symbol, name in google_stocks.items():
    stock = db.get_stock(symbol)
    if stock:
        print(f'\n✅ {symbol} ({name}) - FOUND')
        mcap = stock["market_cap"]/10000000 if stock["market_cap"] else 0
        roe = stock["roe"]*100 if stock["roe"] else 0
        roce = stock["roce"]*100 if stock["roce"] else 0
        prom = stock["held_percent_insiders"]*100 if stock["held_percent_insiders"] else 0
        debt = stock["debt_to_equity"] if stock["debt_to_equity"] else 0
        opmgn = stock["operating_margins"]*100 if stock["operating_margins"] else 0

        print(f'   MCap: {mcap:.0f} Cr')
        print(f'   ROE: {roe:.1f}% {"(MISSING)" if not stock["roe"] else ""}')
        print(f'   ROCE: {roce:.1f}% {"(MISSING)" if not stock["roce"] else ""}')
        print(f'   Promoter: {prom:.1f}% {"(MISSING)" if not stock["held_percent_insiders"] else ""}')
        print(f'   Debt/Equity: {debt:.3f}')
        print(f'   Operating Margin: {opmgn:.1f}% {"(MISSING)" if not stock["operating_margins"] else ""}')

        # Check if it meets criteria
        meets_criteria = True
        if stock['market_cap']/10000000 >= 50000:
            print(f'   ❌ Market cap too high')
            meets_criteria = False
        if not stock['roe'] or stock['roe'] < 0.15:
            print(f'   ❌ ROE < 15%')
            meets_criteria = False
        if not stock['held_percent_insiders'] or stock['held_percent_insiders'] < 0.50:
            print(f'   ❌ Promoter < 50%')
            meets_criteria = False
        if stock['debt_to_equity'] and stock['debt_to_equity'] > 0.5:
            print(f'   ❌ Debt/Equity > 0.5')
            meets_criteria = False

        if meets_criteria:
            print(f'   ✅ MEETS ALL CRITERIA!')
    else:
        print(f'\n❌ {symbol} ({name}) - NOT FOUND in database')

db.close()

# Test 2: Direct SQL to find high quality stocks
print(f'\n{"="*80}')
print('DIRECT SQL: High Quality Stocks (MCap<50000Cr, ROE>15%, Prom>50%, D/E<0.5)')
print('='*80)

import sqlite3
conn = sqlite3.connect('/Users/chanukyanunna/projects/StockUnfolded/cache/stocks.db')
cursor = conn.cursor()

query_sql = """
SELECT
    symbol,
    company_name,
    market_cap/10000000 as mcap_cr,
    roe*100 as roe_pct,
    roce*100 as roce_pct,
    held_percent_insiders*100 as promoter_pct,
    debt_to_equity,
    operating_margins*100 as opmgn_pct
FROM stocks_enhanced
WHERE market_cap < 50000*10000000
    AND roe >= 0.15
    AND held_percent_insiders >= 0.50
    AND debt_to_equity <= 0.5
    AND roe IS NOT NULL
    AND held_percent_insiders IS NOT NULL
ORDER BY roe DESC
LIMIT 20
"""

cursor.execute(query_sql)
results = cursor.fetchall()

print(f'\nFound {len(results)} stocks:\n')
print(f'{"Symbol":<15} {"Company":<35} {"MCap":<10} {"ROE%":<7} {"ROCE%":<7} {"Prom%":<7} {"D/E":<7} {"OpMgn%":<8}')
print('-' * 110)

for row in results:
    symbol, name, mcap, roe, roce, prom, debt, opmgn = row
    roce_display = roce if roce else 0
    opmgn_display = opmgn if opmgn else 0
    print(f'{symbol:<15} {name[:33]:<35} {mcap:<10.0f} {roe:<7.1f} {roce_display:<7.1f} {prom:<7.1f} {debt:<7.2f} {opmgn_display:<8.1f}')

conn.close()
