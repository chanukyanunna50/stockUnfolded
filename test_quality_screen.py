#!/usr/bin/env python3
"""
Test quality screen query
"""
from llm_analyzer import QueryAnalyzer
import json

analyzer = QueryAnalyzer()

query = "stocks with market cap less than 50000 crore, promoter holding more than 50 percent, ROE at least 15 percent, ROCE at least 15 percent, at least 10 percent consistent sales growth, operating margin at least 10 percent and consistently improving, debt to equity less than 0.5, free cash flows, consistent dividends"

print('Testing comprehensive quality screen...\n')
result = analyzer.parse_query(query)

print('LLM Extracted Criteria:')
print(json.dumps(result, indent=2))

# Screen stocks
stocks, error = analyzer.screen_stocks(result, query)
print(f'\n{"="*80}')
print(f'Results: {len(stocks)} stocks found')
if error:
    print(f'Error: {error}')

if stocks:
    print(f'\nTop 15 stocks:')
    print(f'{"Symbol":<15} {"Company":<40} {"MCap(Cr)":<10} {"ROE%":<8} {"ROCE%":<8} {"Prom%":<8} {"D/E":<8}')
    print('-' * 110)
    for stock in stocks[:15]:
        symbol = stock['symbol']
        name = stock['company_name'][:38]
        mcap = stock['market_cap']/10000000
        roe = stock['roe']*100 if stock['roe'] else 0
        roce = stock['roce']*100 if stock['roce'] else 0
        prom = stock['held_percent_insiders']*100 if stock['held_percent_insiders'] else 0
        debt = stock['debt_to_equity'] if stock['debt_to_equity'] else 0
        print(f'{symbol:<15} {name:<40} {mcap:<10.0f} {roe:<8.1f} {roce:<8.1f} {prom:<8.1f} {debt:<8.2f}')

# Check if Google's suggested stocks are in our database
print(f'\n{"="*80}')
print('Checking Google\'s suggested stocks in our database:\n')

google_stocks = ['KSOLVES', 'GILLETTE', 'SWARAJENG', 'VINATIORGAN', 'MAYURUNIQ']

from database import StockDatabase
db = StockDatabase()

for symbol in google_stocks:
    stock = db.get_stock_by_symbol(symbol)
    if stock:
        print(f'{symbol:<15} Found!')
        print(f'  MCap: {stock["market_cap"]/10000000:.0f} Cr, ROE: {stock["roe"]*100:.1f}%, ROCE: {stock["roce"]*100 if stock["roce"] else 0:.1f}%, Promoter: {stock["held_percent_insiders"]*100:.1f}%, D/E: {stock["debt_to_equity"]:.3f}')
    else:
        print(f'{symbol:<15} NOT FOUND in database')

db.close()
