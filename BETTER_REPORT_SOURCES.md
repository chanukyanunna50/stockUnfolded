# Better Sources for Annual Reports - Updated Strategy

## 🎯 Problem with Current Approach
- Web search finds wrong PDFs (compliance reports, announcements)
- No validation of actual annual reports
- Unreliable sources

## ✅ Better Sources (Based on Research)

### **Tier 1: Structured Data Platforms (Best)**

#### 1. **Screener.in** ⭐⭐⭐⭐⭐
- **URL Pattern:** `https://www.screener.in/company/{SYMBOL}/consolidated/`
- **Pros:**
  - Centralized Annual Reports dashboard
  - Direct links to BSE filings
  - Clean, structured interface
  - Free access
- **Cons:**
  - JavaScript-heavy (needs Selenium/Playwright)
- **Implementation:**
  ```python
  # Navigate to company page
  # Click "Annual Reports" section
  # Extract BSE PDF links
  ```

#### 2. **Trendlyne** ⭐⭐⭐⭐⭐
- **URL Pattern:** `https://trendlyne.com/equity/{SYMBOL}/annual-reports/`
- **Pros:**
  - Dedicated Annual Reports database
  - Search inside filings feature
  - Well-organized
- **Cons:**
  - May require registration
- **Implementation:**
  ```python
  # Access reports page
  # Filter by year
  # Download PDF
  ```

#### 3. **PRIMEINFOBASE** ⭐⭐⭐⭐
- **URL:** Professional database
- **Pros:**
  - 28,000+ annual reports catalog
  - Designed for research and bulk access
  - High quality, verified reports
- **Cons:**
  - Likely paid service
  - Professional/institutional use
- **Use Case:** For serious/commercial use

### **Tier 2: Official Structured Data (Most Reliable)**

#### 4. **NSE XBRL Portal** ⭐⭐⭐⭐⭐
- **URL:** `https://www.nseindia.com/companies-listing/corporate-filings-financial-results`
- **Pros:**
  - XML-based structured data
  - Easy to parse (no PDF extraction needed!)
  - Official source
  - Machine-readable
- **Cons:**
  - Limited to financial data (not full annual report narrative)
- **Implementation:**
  ```python
  import xml.etree.ElementTree as ET

  # Download XBRL file
  # Parse XML for financial metrics
  # Much cleaner than PDF parsing!
  ```

### **Tier 3: Pre-Extracted Data Services**

#### 5. **Finanvo**
- Pre-extracted datasets
- CSV/Excel formats
- Professional workflows

#### 6. **Technowire**
- Pre-extracted data
- Subscription service
- Bulk data access

#### 7. **MCADownload / EformDownloader**
- Bulk download tools
- MCA portal access
- Specialized retrieval

## 🎯 Recommended Strategy

### **For MVP (Quick Start):**

Use a **manual-first approach** with smart helpers:

```python
class ImprovedReportFetcher:
    def get_annual_report(symbol, year):
        # 1. Check cache
        if cached:
            return cache_path

        # 2. Provide direct links to user
        suggestions = [
            f"https://www.screener.in/company/{symbol}/consolidated/",
            f"https://trendlyne.com/equity/{symbol}/annual-reports/",
            f"https://www.bseindia.com/ (search {symbol})"
        ]

        # 3. Allow manual upload
        pdf_path = upload_pdf_dialog(suggestions)

        # 4. Cache for future
        cache_pdf(pdf_path, symbol, year)

        return pdf_path
```

**Pros:**
- ✅ Always gets correct report
- ✅ No scraping headaches
- ✅ User validates quality
- ✅ Simple to implement (1 hour)

### **For Production (Full Automation):**

Use Selenium with Screener.in:

```python
from selenium import webdriver
from selenium.webdriver.common.by import By

class AutomatedFetcher:
    def get_report_from_screener(symbol, year):
        driver = webdriver.Chrome()

        # 1. Go to Screener.in
        driver.get(f"https://www.screener.in/company/{symbol}/")

        # 2. Wait for page load
        time.sleep(2)

        # 3. Find annual reports section
        reports_section = driver.find_element(By.ID, "annual-reports")

        # 4. Get PDF link for year
        for link in reports_section.find_elements(By.TAG_NAME, "a"):
            if str(year) in link.text and ".pdf" in link.get_attribute("href"):
                pdf_url = link.get_attribute("href")
                driver.quit()
                return pdf_url

        driver.quit()
        return None
```

### **For Data Analysis (Skip PDFs):**

Use XBRL instead:

```python
class XBRLFetcher:
    def get_financial_data(symbol, year):
        # 1. Get XBRL file from NSE
        xbrl_url = f"https://www.nseindia.com/api/xbrl/{symbol}/{year}"

        # 2. Parse XML
        tree = ET.fromstring(xbrl_data)

        # 3. Extract metrics directly
        return {
            'revenue': extract_value(tree, 'Revenue'),
            'net_income': extract_value(tree, 'ProfitLoss'),
            'total_assets': extract_value(tree, 'Assets'),
            # Much cleaner than PDF parsing!
        }
```

## 📊 Comparison Matrix

| Source | Automation | Reliability | Cost | Speed | Coverage |
|--------|-----------|-------------|------|-------|----------|
| Screener.in | Medium | High | Free | Fast | 90% |
| Trendlyne | Medium | High | Free | Fast | 85% |
| PRIMEINFOBASE | High | Very High | Paid | Very Fast | 95% |
| NSE XBRL | High | Very High | Free | Very Fast | 100% (data only) |
| Manual Upload | Manual | 100% | Free | Slow | 100% |
| Web Search (Current) | High | Low | Free | Fast | 50% (wrong PDFs) |

## 🎯 My Recommendation

### **Phase 1 (This Week):** Manual + Smart Links
```python
def get_report(symbol, year):
    # Show user helpful links
    print(f"Get report from:")
    print(f"1. https://www.screener.in/company/{symbol}/")
    print(f"2. https://trendlyne.com/equity/{symbol}/annual-reports/")

    # Allow upload
    pdf_path = input("Enter downloaded PDF path: ")

    # Validate and cache
    if validate_annual_report(pdf_path):
        cache_report(pdf_path, symbol, year)
        return pdf_path
```

**Time to implement:** 1 hour
**Success rate:** 100% (user validates)
**User effort:** 2 minutes per stock

### **Phase 2 (Later):** Automate with Selenium
- Use Selenium + Screener.in
- Fully automated
- Time: 4-6 hours
- Success rate: 90%+

### **Phase 3 (Future):** XBRL Data
- Skip PDFs entirely
- Use structured XBRL
- Much cleaner for metrics
- Time: 3-4 hours

## 💡 Immediate Action

**For your DCB Bank use case:**

1. **Manual approach** (2 minutes):
   - Visit: https://www.screener.in/company/DCBBANK/
   - Click "Annual Reports"
   - Download PDF
   - Upload to app

2. **Verify it's correct:**
   - Check page count (should be 100+ pages)
   - Check file size (should be 5-50 MB)
   - Check first page (should say "Annual Report" or "Integrated Report")

3. **Cache it:**
   - App stores for future instant access

## 🤔 Your Decision

Which approach do you want?

**A. Manual + Smart Links** (Fast to build, 100% accurate)
- Time: 1 hour
- User effort: 2 min/stock
- Quality: Perfect

**B. Selenium Automation** (Slow to build, 90% accurate)
- Time: 4-6 hours
- User effort: 0
- Quality: Good

**C. XBRL Data Only** (Skip PDF reports, use structured data)
- Time: 3-4 hours
- User effort: 0
- Quality: Perfect (but only metrics, no narrative)

**My recommendation:** **Start with A**, add B later if needed.
