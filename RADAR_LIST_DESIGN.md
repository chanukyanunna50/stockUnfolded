# Radar List + Deep Analysis - Design Document

## 📋 Overview

A comprehensive watchlist system with deep analysis capabilities for tracking and researching stocks.

## 🎯 Goals

1. **Track stocks** - Save interesting stocks to a radar list for monitoring
2. **Deep analysis** - Get detailed analysis beyond basic metrics
3. **Access reports** - Download and analyze annual reports, quarterly results, etc.
4. **Monitor updates** - Track latest filings, news, and corporate actions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     StockUnfolded App                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Tab 1: Stock Search    Tab 2: Query History                │
│  Tab 3: 📡 Radar List   Tab 4: 📊 Deep Analysis             │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Watchlist   │    │    Report    │    │   Analysis   │
│   Manager    │    │   Fetcher    │    │    Engine    │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  SQLite DB   │    │  PDF Parser  │    │  LLM (Groq)  │
│ (watchlist)  │    │   + Cache    │    │  Analysis    │
└──────────────┘    └──────────────┘    └──────────────┘
```

## 🗂️ Components

### 1. Watchlist Manager (`watchlist_manager.py`)

**Purpose:** Manage radar list of stocks

**Features:**
- ✅ Add stock to watchlist
- ✅ Remove stock from watchlist
- ✅ Get all watchlist stocks
- ✅ Add notes/tags to stocks
- ✅ Track when added
- ✅ Store custom metrics/alerts

**Database Schema:**
```sql
CREATE TABLE watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL UNIQUE,
    company_name TEXT,
    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    tags TEXT,  -- JSON array: ["value", "growth", "dividend"]
    target_price REAL,
    stop_loss REAL,
    alert_on_price BOOLEAN,
    last_checked TIMESTAMP
);

CREATE TABLE watchlist_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    snapshot_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    price REAL,
    market_cap REAL,
    pe_ratio REAL,
    -- Store historical snapshots for tracking
);
```

**API:**
```python
class WatchlistManager:
    def add_stock(symbol, notes=None, tags=None)
    def remove_stock(symbol)
    def get_all_stocks()
    def update_notes(symbol, notes)
    def add_tag(symbol, tag)
    def set_alerts(symbol, target_price, stop_loss)
    def take_snapshot(symbol)  # Store current metrics
    def get_snapshots(symbol, days=30)  # Historical tracking
```

### 2. Report Fetcher (`report_fetcher.py`)

**Purpose:** Download annual reports, quarterly results, and other filings

**Data Sources:**

#### A. BSE India (Official Exchange)
- URL: `https://www.bseindia.com/`
- **Available:**
  - Annual Reports
  - Quarterly Results
  - Board Meetings
  - Corporate Announcements
  - Shareholding Patterns

#### B. NSE India (Official Exchange)
- URL: `https://www.nseindia.com/`
- **Available:**
  - Corporate Information
  - Financial Results
  - Corporate Actions
  - Shareholding Data

#### C. Company Websites
- Most companies have investor relations page
- Direct download of annual reports
- Example: `https://www.relianceindustries.com/investor-relations`

#### D. SEBI (Regulatory)
- URL: `https://www.sebi.gov.in/`
- **Available:**
  - Major filings
  - Compliance reports
  - Regulatory announcements

#### E. MoneyControl / Screener (Aggregators)
- Pre-aggregated data
- Easy to scrape
- Less reliable but faster

**Features:**
```python
class ReportFetcher:
    def search_annual_report(symbol, year)
    def download_annual_report(symbol, year, save_path)
    def get_quarterly_results(symbol, quarter, year)
    def get_latest_announcements(symbol, days=30)
    def get_shareholding_pattern(symbol, quarter)
    def get_board_meetings(symbol, upcoming=True)
    def check_data_availability(symbol)
```

**Caching Strategy:**
- Store downloaded PDFs in `cache/reports/{symbol}/`
- Store metadata in SQLite
- Don't re-download if file exists and is recent

### 3. Analysis Engine (`analysis_engine.py`)

**Purpose:** Deep analysis using LLM + financial data

**Analysis Types:**

#### A. Financial Analysis
- Trend analysis (5-10 years)
- Ratio analysis (profitability, liquidity, leverage)
- Peer comparison
- Sector benchmarking

#### B. Annual Report Analysis (Using LLM)
- Management Discussion & Analysis (MD&A)
- Risk factors extraction
- Future plans identification
- Red flags detection
- Competitive advantages

#### C. Sentiment Analysis
- Management tone analysis
- Risk disclosure patterns
- Growth narrative consistency

#### D. Custom Analysis
- User-defined queries on reports
- "What are the expansion plans?"
- "What risks did management highlight?"
- "How is the company positioned vs competitors?"

**Features:**
```python
class AnalysisEngine:
    def analyze_financials(symbol, years=5)
    def analyze_annual_report(pdf_path)
    def extract_md_section(pdf_path)
    def identify_risks(report_text)
    def identify_opportunities(report_text)
    def compare_with_peers(symbol, peer_symbols)
    def custom_query(report_text, question)
    def generate_summary(symbol, include_reports=True)
```

## 🎨 User Interface Design

### Tab 3: 📡 Radar List

```
┌─────────────────────────────────────────────────────────┐
│  📡 My Radar List (5 stocks)                   [+ Add]   │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │ TCS - Tata Consultancy Services       [Remove]   │  │
│  │ Added: 2025-02-10  |  Tags: IT, Growth           │  │
│  │ Current: ₹2,706  |  Target: ₹3,000  |  PE: 20.5 │  │
│  │ Notes: Good fundamentals, watching for dip       │  │
│  │                                                    │  │
│  │ [📊 View Analysis] [📄 Get Reports] [📈 Track]   │  │
│  └──────────────────────────────────────────────────┘  │
│                                                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │ RELIANCE - Reliance Industries        [Remove]   │  │
│  │ ...                                                │  │
│  └──────────────────────────────────────────────────┘  │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

**Features:**
- List all watchlist stocks
- Quick metrics display
- Add/remove stocks
- Edit notes and tags
- Set price alerts
- Quick actions (Analysis, Reports, Track)

### Tab 4: 📊 Deep Analysis

```
┌─────────────────────────────────────────────────────────┐
│  📊 Deep Analysis - RELIANCE                             │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  [Financial Analysis] [Reports] [Custom Query]           │
│                                                           │
│  📈 Financial Trends (Last 5 Years)                     │
│  ─────────────────────────────────────                   │
│  Revenue Growth:    12% CAGR                             │
│  Profit Growth:     15% CAGR                             │
│  ROE:               14.2% (Stable)                       │
│  Debt/Equity:       0.42 (Improving)                     │
│                                                           │
│  📄 Latest Annual Report (FY2024)                       │
│  ─────────────────────────────────────                   │
│  [Download PDF] [Analyze with AI]                        │
│                                                           │
│  Key Highlights from MD&A:                               │
│  • Expanding renewable energy capacity                   │
│  • New retail formats being tested                       │
│  • Digital services growth 25% YoY                       │
│                                                           │
│  🔍 Custom Analysis                                     │
│  ─────────────────────────────────────                   │
│  Ask: "What are the main risks?"                         │
│  [Analyze]                                               │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

## 🔄 User Flow

### Flow 1: Add Stock to Radar
```
1. User searches/finds stock in query results
2. Clicks "Add to Radar" button
3. Modal opens:
   - Add notes (optional)
   - Add tags (optional)
   - Set alerts (optional)
4. Stock saved to watchlist
5. Redirected to Radar List tab
```

### Flow 2: Deep Analysis
```
1. User opens Radar List
2. Clicks "View Analysis" on a stock
3. System:
   - Fetches latest financial data
   - Checks if annual report available
   - Shows analysis options
4. User selects analysis type:
   - Financial Trends
   - Report Analysis
   - Custom Query
5. System processes and displays results
```

### Flow 3: Report Download & Analysis
```
1. User clicks "Get Reports" for a stock
2. System:
   - Searches BSE/NSE for reports
   - Shows available reports
3. User selects report (e.g., Annual Report 2024)
4. System:
   - Downloads PDF
   - Caches locally
   - Extracts text
5. User can:
   - View report
   - Analyze with AI
   - Ask custom questions
```

## 🛠️ Technical Implementation

### Phase 1: Watchlist Manager (Core)
**Time: 30-45 mins**
- Create watchlist_manager.py
- SQLite database setup
- Basic CRUD operations
- Add Radar List tab to app

### Phase 2: Report Fetcher (Data Sources)
**Time: 1-2 hours**
- Create report_fetcher.py
- Implement BSE scraper
- Implement NSE scraper
- PDF download and caching
- Metadata storage

### Phase 3: Analysis Engine (Intelligence)
**Time: 1-2 hours**
- Create analysis_engine.py
- Financial trend analysis
- LLM-based report analysis
- Custom query interface
- Integration with existing PDF processor

### Phase 4: UI Integration (Polish)
**Time: 1 hour**
- Add "Add to Radar" buttons in search results
- Create Radar List tab UI
- Create Deep Analysis tab UI
- Wire up all components

## 📊 Data Storage

```
cache/
├── reports/
│   ├── RELIANCE/
│   │   ├── annual_report_2024.pdf
│   │   ├── annual_report_2023.pdf
│   │   └── quarterly_Q4_2024.pdf
│   └── TCS/
│       └── annual_report_2024.pdf
├── watchlist.db
└── query_logs.db
```

## 🔒 Considerations

### Legal & Compliance
- ✅ Public data only (BSE/NSE are public)
- ✅ Respect robots.txt
- ✅ Rate limiting for scraping
- ✅ Cache to minimize requests
- ⚠️ No redistribution of paid data

### Performance
- Cache everything possible
- Lazy load reports (download on demand)
- Background tasks for heavy analysis
- Show progress indicators

### Error Handling
- Handle missing reports gracefully
- Fallback data sources
- Clear error messages
- Retry logic with backoff

## 🎯 MVP Features (Must Have)

1. ✅ Add/remove stocks to watchlist
2. ✅ View watchlist with basic metrics
3. ✅ Download annual reports from BSE
4. ✅ Extract MD&A section from reports
5. ✅ LLM analysis of reports
6. ✅ Custom queries on reports

## 🚀 Nice to Have (Future)

- [ ] Price alerts via email/notifications
- [ ] Automatic daily snapshots
- [ ] Peer comparison tool
- [ ] Portfolio tracking
- [ ] News integration
- [ ] Earnings call transcripts
- [ ] Quarterly results auto-fetch
- [ ] Sector rotation tracking
- [ ] Technical analysis charts

## 📈 Success Metrics

1. Users can add stocks to watchlist in < 2 clicks
2. Reports download in < 10 seconds
3. AI analysis completes in < 30 seconds
4. 90% of NSE/BSE stocks have reports available

## ❓ Open Questions

1. **Which exchange to prioritize?** BSE or NSE?
   - **Recommendation:** Start with NSE (more liquid, better data)

2. **How far back for reports?** Last 5 years? 10 years?
   - **Recommendation:** Last 5 years (sufficient for analysis)

3. **Real-time vs cached?** How fresh should data be?
   - **Recommendation:** Daily refresh for watchlist, cache reports indefinitely

4. **LLM usage limits?** Groq has rate limits
   - **Recommendation:** Cache AI analysis results, batch requests

---

## 🤔 Your Feedback Needed

Before I start building, please confirm:

1. **Priority:** Watchlist first, then reports, then analysis? Or all together?
2. **Data Source:** NSE or BSE? (I recommend NSE)
3. **Report Types:** Annual reports only, or also quarterly results?
4. **Analysis Depth:** Quick summaries or detailed analysis?
5. **UI Location:** Separate tabs or integrate into existing tabs?

Please review this design and let me know:
- ✅ Approve as-is and start building
- 🔄 Suggest modifications
- ❓ Ask questions or clarifications
