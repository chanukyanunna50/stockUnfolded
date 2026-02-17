# Report Fetcher - Technical Implementation Guide

## 🎯 Goal
Download annual reports, quarterly results, and announcements for Indian stocks.

## 🚧 Challenges

### NSE India (www.nseindia.com)
- ❌ Requires cookies and session management
- ❌ Anti-bot protection (Cloudflare)
- ❌ Dynamic content (React-based)
- ⚠️ Can block IP if too many requests
- 💡 **Solution:** Use specific API endpoints with proper headers

### BSE India (www.bseindia.com)
- ✅ More accessible than NSE
- ⚠️ Still requires proper headers
- ✅ Has predictable URL patterns
- 💡 **Solution:** Direct API calls with headers

### Alternative Sources
- ✅ MoneyControl (easiest but less comprehensive)
- ✅ Screener.in (good for basic data)
- ✅ Company websites (direct but inconsistent)

## 🛠️ Implementation Strategies

### **Strategy 1: BSE India (Recommended for MVP)**

BSE provides direct download links for annual reports if you know the structure.

#### Example URL Pattern:
```
https://www.bseindia.com/corporates/ann.aspx?scrip=<SCRIP_CODE>&dur=A
```

Where:
- `scrip=500325` (RELIANCE scrip code on BSE)
- `dur=A` (Annual reports)
- `dur=Q` (Quarterly results)

#### Implementation:

```python
import requests
from bs4 import BeautifulSoup

class BSEReportFetcher:
    BASE_URL = "https://www.bseindia.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.bseindia.com/'
        })

    def get_scrip_code(self, symbol):
        """Convert NSE symbol to BSE scrip code"""
        # Mapping or API call to get BSE code
        # Example: RELIANCE -> 500325
        # This requires a mapping table or API call
        pass

    def get_annual_reports(self, scrip_code, years=5):
        """Fetch list of available annual reports"""
        url = f"{self.BASE_URL}/corporates/ann.aspx?scrip={scrip_code}&dur=A"

        response = self.session.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Parse the table to get download links
        reports = []
        # ... parsing logic
        return reports

    def download_report(self, download_url, save_path):
        """Download PDF from BSE"""
        response = self.session.get(download_url, stream=True)
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
```

#### Challenges:
- Need BSE scrip code (different from NSE symbol)
- URL structure may change
- Need to parse HTML tables

---

### **Strategy 2: NSE India (More Reliable but Complex)**

NSE has JSON APIs but requires session cookies.

#### API Endpoints:

1. **Corporate Information:**
```
https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE
```

2. **Financial Results:**
```
https://www.nseindia.com/api/corporates-financial-results?symbol=RELIANCE
```

#### Implementation:

```python
import requests
import time

class NSEReportFetcher:
    BASE_URL = "https://www.nseindia.com"

    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://www.nseindia.com/',
            'X-Requested-With': 'XMLHttpRequest'
        }
        self._init_session()

    def _init_session(self):
        """Initialize session with cookies"""
        # Visit homepage to get cookies
        self.session.get(self.BASE_URL, headers=self.headers, timeout=10)
        time.sleep(1)

    def get_corporate_actions(self, symbol):
        """Get corporate actions including announcements"""
        url = f"{self.BASE_URL}/api/corporates-corporateActions?index=equities&symbol={symbol}"

        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def get_financial_results(self, symbol):
        """Get quarterly/annual results"""
        url = f"{self.BASE_URL}/api/corporates-financial-results?symbol={symbol}"

        response = self.session.get(url, headers=self.headers, timeout=10)
        return response.json()
```

#### Challenges:
- Need to maintain session cookies
- Rate limiting (1-2 requests per second max)
- May get blocked if too aggressive

---

### **Strategy 3: MoneyControl (Easiest, Good Backup)**

MoneyControl aggregates reports and has simpler structure.

#### URL Pattern:
```
https://www.moneycontrol.com/company-facts/{company-slug}/results/{company-code}
```

Example:
```
https://www.moneycontrol.com/company-facts/relianceindustries/results/RI
```

#### Implementation:

```python
class MoneyControlFetcher:
    BASE_URL = "https://www.moneycontrol.com"

    def search_company(self, symbol):
        """Search for company slug"""
        search_url = f"{self.BASE_URL}/stocks/company_info/stock_news.php"
        # ... search logic
        return company_slug

    def get_results_page(self, company_slug):
        """Scrape results page for download links"""
        url = f"{self.BASE_URL}/company-facts/{company_slug}/results"
        # ... parse and extract PDF links
```

---

### **Strategy 4: Company Websites (Direct but Manual)**

Most companies have investor relations pages with direct PDF links.

#### Common Patterns:
```
https://www.{company}.com/investor-relations/
https://www.{company}.com/investors/
https://www.{company}.com/annual-reports/
```

#### Implementation:

```python
class CompanyWebsiteFetcher:
    INVESTOR_RELATIONS_PATTERNS = [
        "/investor-relations/",
        "/investors/",
        "/annual-reports/",
        "/financial-results/"
    ]

    def find_investor_page(self, company_website):
        """Try common IR page URLs"""
        for pattern in self.INVESTOR_RELATIONS_PATTERNS:
            url = f"{company_website}{pattern}"
            # Check if URL exists
            # ...

    def extract_report_links(self, ir_page_url):
        """Parse IR page for PDF links"""
        # Look for links containing "annual", "report", ".pdf"
        # ...
```

---

## 🎯 **Recommended Hybrid Approach**

Use a **waterfall strategy**:

```python
class ReportFetcher:
    def __init__(self):
        self.nse = NSEReportFetcher()
        self.bse = BSEReportFetcher()
        self.moneycontrol = MoneyControlFetcher()
        self.company = CompanyWebsiteFetcher()

    def get_annual_report(self, symbol, year):
        """Try multiple sources in order"""

        # 1. Try NSE first (most reliable)
        report = self.nse.get_report(symbol, year)
        if report:
            return report

        # 2. Try BSE (fallback)
        report = self.bse.get_report(symbol, year)
        if report:
            return report

        # 3. Try MoneyControl (easier but less comprehensive)
        report = self.moneycontrol.get_report(symbol, year)
        if report:
            return report

        # 4. Try company website (last resort)
        report = self.company.get_report(symbol, year)
        if report:
            return report

        return None  # Report not found
```

---

## 📦 Required Libraries

```bash
pip install requests beautifulsoup4 lxml selenium
```

Optional for complex cases:
```bash
pip install playwright  # For JavaScript-heavy sites
```

---

## 🔒 Best Practices

### 1. Rate Limiting
```python
import time
from functools import wraps

def rate_limit(calls_per_second=1):
    min_interval = 1.0 / calls_per_second
    last_called = [0.0]

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            wait = min_interval - elapsed
            if wait > 0:
                time.sleep(wait)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

@rate_limit(calls_per_second=1)
def fetch_data(url):
    # Only called once per second max
    pass
```

### 2. Caching
```python
import hashlib
import os

class CachedFetcher:
    def __init__(self, cache_dir="cache/reports"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def get_cache_path(self, symbol, report_type, year):
        """Generate consistent cache file path"""
        filename = f"{symbol}_{report_type}_{year}.pdf"
        return os.path.join(self.cache_dir, symbol, filename)

    def is_cached(self, cache_path):
        """Check if file exists and is recent (< 90 days)"""
        if not os.path.exists(cache_path):
            return False

        # Check file age
        file_age_days = (time.time() - os.path.getmtime(cache_path)) / 86400
        return file_age_days < 90

    def get_report(self, symbol, year):
        cache_path = self.get_cache_path(symbol, "annual", year)

        if self.is_cached(cache_path):
            return cache_path  # Return cached file

        # Download and cache
        pdf_content = self._download_report(symbol, year)
        if pdf_content:
            with open(cache_path, 'wb') as f:
                f.write(pdf_content)
            return cache_path

        return None
```

### 3. Error Handling
```python
import logging

logger = logging.getLogger(__name__)

class RobustFetcher:
    MAX_RETRIES = 3

    def fetch_with_retry(self, url):
        for attempt in range(self.MAX_RETRIES):
            try:
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed after {self.MAX_RETRIES} attempts")
                    return None
```

---

## 🧪 Testing Strategy

### 1. Test with Known Stocks
```python
TEST_SYMBOLS = ["RELIANCE", "TCS", "INFY", "HDFCBANK"]

for symbol in TEST_SYMBOLS:
    report = fetcher.get_annual_report(symbol, 2024)
    assert report is not None, f"Failed to fetch {symbol}"
```

### 2. Test Each Source Individually
```python
# Test NSE
nse_report = nse_fetcher.get_report("RELIANCE", 2024)
print(f"NSE: {'✅' if nse_report else '❌'}")

# Test BSE
bse_report = bse_fetcher.get_report("RELIANCE", 2024)
print(f"BSE: {'✅' if bse_report else '❌'}")
```

---

## 📊 Example Usage

```python
# Initialize fetcher
fetcher = ReportFetcher()

# Get annual report
report_path = fetcher.get_annual_report("RELIANCE", 2024)

if report_path:
    print(f"Downloaded: {report_path}")

    # Process with PDF analyzer
    from pdf_processor import AnnualReportProcessor

    processor = AnnualReportProcessor()
    md_section = processor.find_md_section(report_path)

    if md_section:
        print("Management Discussion & Analysis:")
        print(md_section[:500])
else:
    print("Report not available")
```

---

## ⚠️ Limitations & Workarounds

### Issue 1: CAPTCHA
**Problem:** NSE/BSE may show CAPTCHA
**Solution:**
- Use Selenium with undetected-chromedriver
- Or use manual download + cache approach
- Or rely on MoneyControl/company sites

### Issue 2: Dynamic Content
**Problem:** JavaScript-rendered content
**Solution:**
```python
from playwright.sync_api import sync_playwright

def fetch_with_playwright(url):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url)
        page.wait_for_load_state('networkidle')
        content = page.content()
        browser.close()
        return content
```

### Issue 3: IP Blocking
**Problem:** Too many requests = IP ban
**Solution:**
- Aggressive caching
- Rate limiting (1 req/sec)
- Use proxies if needed
- Respect robots.txt

---

## 🎯 MVP Implementation Plan

### Phase 1: Basic Fetcher (Start Here)
1. Implement MoneyControl fetcher (easiest)
2. Add caching layer
3. Test with 5-10 stocks
4. **Goal:** Download annual reports reliably

### Phase 2: Add NSE/BSE
1. Implement NSE API calls
2. Add BSE scraper as fallback
3. Implement waterfall strategy
4. **Goal:** Cover 90%+ of stocks

### Phase 3: Enhancements
1. Add quarterly results
2. Add corporate announcements
3. Add company website scraping
4. **Goal:** Comprehensive data coverage

---

## 🤔 Practical Reality Check

**What Actually Works:**
- ✅ MoneyControl scraping (easiest, 70% coverage)
- ✅ NSE API with proper headers (reliable but complex)
- ⚠️ BSE scraping (works but structure changes)
- ⚠️ Company websites (inconsistent)

**What Doesn't Work Well:**
- ❌ Aggressive scraping (gets blocked)
- ❌ No rate limiting (IP ban)
- ❌ No caching (waste bandwidth)

**Recommended Start:**
1. Start with **MoneyControl** for MVP
2. Add **caching** immediately
3. Add **NSE** for better coverage
4. Keep **BSE** as fallback

---

## 📝 Summary

| Source | Ease | Coverage | Reliability | Recommendation |
|--------|------|----------|-------------|----------------|
| MoneyControl | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | **Start here** |
| NSE API | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Add second |
| BSE Scraping | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | Fallback |
| Company Sites | ⭐⭐ | ⭐⭐ | ⭐⭐ | Last resort |

**Best Strategy:** Hybrid approach with MoneyControl + NSE + Caching
