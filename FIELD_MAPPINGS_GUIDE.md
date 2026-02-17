# Field Mappings Guide

## What is field_mappings.txt?

The `field_mappings.txt` file allows you to teach the AI your preferred terminology for stock data fields. When you query in natural language, the AI will understand your terms and map them to the correct database fields.

## How to Use

1. **Open the file**: [field_mappings.txt](field_mappings.txt)

2. **Add your terminology**: For each field, add your preferred terms after the colon:

```
pe_ratio : PE, P/E, price to earnings, PE ratio, PER
market_cap : mcap, market capitalisation, cap
roe : ROE, return on equity, return on networth
```

3. **Leave blank if you use standard terms**: If you already use the field name, just leave it as is:

```
dividend_yield :
beta :
```

4. **Save and restart**: Save the file. The changes will be picked up automatically by the LLM on next query.

## Examples

### Before Adding Mappings
❌ "Show me stocks with good networth return" → **Not understood**

### After Adding Mapping
```
roe : ROE, return on equity, return on networth
```
✅ "Show me stocks with good networth return" → **Filters by ROE > 15%**

---

### Before Adding Mappings
❌ "Find stocks with mcap more than 1 lack crore" → **Not understood**

### After Adding Mapping
```
market_cap : mcap, market capitalisation, market cap in crores, cap
```
✅ "Find stocks with mcap more than 1 lack crore" → **Filters by market_cap > 100000 crores**

---

### Before Adding Mappings
❌ "Get stocks with low leverage" → **Not understood**

### After Adding Mapping
```
debt_to_equity : D/E, debt to equity, D/E ratio, leverage ratio, leverage
```
✅ "Get stocks with low leverage" → **Filters by debt_to_equity < 1.0**

## Common Indian Stock Market Terminology

Here are some commonly used terms you might want to add:

| Database Field | Common Indian Terms |
|---------------|-------------------|
| `market_cap` | mcap, cap, market cap in crores |
| `pe_ratio` | PE, P/E, PER, price to earnings |
| `dividend_yield` | div yield, dividend %, yield |
| `roe` | ROE, return on equity, return on networth |
| `roce` | ROCE, return on capital employed |
| `debt_to_equity` | D/E ratio, leverage, D/E |
| `profit_margins` | profit margin, net margin, NPM, PAT margin |
| `operating_margins` | operating margin, OPM, EBIT margin |
| `total_revenue` | sales, turnover, topline |
| `net_income_to_common` | net profit, PAT, profit after tax |
| `current_price` | CMP, LTP, last traded price |
| `held_percent_insiders` | promoter holding, insider holding |

## Tips

1. **Add multiple variants**: Include all ways you might refer to a field
   ```
   pe_ratio : PE, P/E, price to earnings, PE ratio, PER, price earnings ratio
   ```

2. **Use commas to separate**: Separate different terms with commas

3. **Include abbreviations**: Add common abbreviations
   ```
   return_on_equity : ROE, RoE, return on equity, return on networth, equity returns
   ```

4. **Regional terminology**: Include terms specific to Indian markets
   ```
   held_percent_insiders : promoter holding, promoter stake, insider holding
   total_revenue : sales, turnover, topline, revenue
   ```

5. **Units matter**: If you mention units in queries, add them
   ```
   market_cap : mcap, market cap, market cap in crores, cap in cr
   ```

## How It Works

When you ask: **"Show me IT stocks with mcap more than 1 lakh crore and good ROE"**

1. The AI reads your field_mappings.txt
2. It sees: `market_cap : mcap` and `roe : ROE, return on equity`
3. It understands "mcap" = market_cap and "good ROE" = roe > 15
4. It queries the database with: `market_cap > 100000 AND roe > 15`

## File Location

The field mappings are stored in:
```
/Users/chanukyanunna/projects/StockUnfolded/field_mappings.txt
```

## Already Configured Mappings

I've already added some common terminology in your file. You can:
- ✅ Keep what makes sense
- ✏️ Modify to match your style
- ➕ Add more terms you use
- ❌ Remove terms you don't use

## Need Help?

The file is structured with categories (Basic Info, Price Data, etc.) to make it easy to find fields. Each section is clearly marked with headers like:

```
# ==================== VALUATION RATIOS ====================
```

Simply scroll to the relevant section and add your terms!
