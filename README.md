# StockUnfolded - Indian Stock Research App

A comprehensive stock research application for Indian equities (NSE/BSE) that automates fundamental analysis and extracts insights from annual reports.

## Features

- 📊 Automated financial data retrieval (earnings, balance sheets, cash flow)
- 📄 Annual report PDF extraction and analysis
- 🤖 AI-powered insight extraction from management discussions
- 🔍 Web search integration for supplementary research
- 📈 Interactive dashboards with 3-year trend analysis

## Tech Stack

- **Python 3.9+** - Core language
- **yfinance** - Financial data from Yahoo Finance
- **Streamlit** - Interactive web UI
- **pdfplumber** - PDF text extraction (reused from PateProject)
- **SQLite** - Local data caching
- **Groq LLM** - AI analysis of reports (optional)

## Architecture

```
┌─────────────┐
│  Streamlit  │ (Interactive UI)
│     UI      │
└──────┬──────┘
       │
       ├──────────────┬──────────────┬───────────────┐
       │              │              │               │
   Data Ingestion  PDF Analysis   LLM Insights   WebSearch
   (yfinance)     (pdfplumber)    (Groq)       (DuckDuckGo)
       │              │              │               │
       └──────────────┴──────────────┴───────────────┘
                           │
                      ┌────▼────┐
                      │ SQLite  │
                      └─────────┘
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

## Project Structure

```
StockUnfolded/
├── app.py                 # Main Streamlit app
├── data_ingestion/        # yfinance + NSE data fetchers
├── pdf_processor/         # PDF extraction (from PateProject)
├── llm_analyzer/          # LLM-based insights
├── web_search/            # Supplementary research
├── cache/                 # SQLite cache
└── requirements.txt       # Python dependencies
```

## Data Sources

- **Financial Data**: Yahoo Finance (via yfinance)
- **Annual Reports**: NSE/BSE corporate filings
- **News**: DuckDuckGo web search

## Roadmap

- [x] Phase 1: Project setup
- [ ] Phase 2: Financial data ingestion
- [ ] Phase 3: PDF extraction
- [ ] Phase 4: Streamlit dashboard
- [ ] Phase 5: LLM analysis integration

