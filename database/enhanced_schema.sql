-- Enhanced Stock Database Schema
-- Captures ALL important fields from Yahoo Finance (170+ fields)

CREATE TABLE IF NOT EXISTS stocks_enhanced (
    -- Primary Key
    symbol TEXT PRIMARY KEY,

    -- ===== BASIC INFORMATION =====
    company_name TEXT,
    long_name TEXT,
    short_name TEXT,
    sector TEXT,
    industry TEXT,
    industry_disp TEXT,
    website TEXT,
    exchange TEXT,
    currency TEXT,
    country TEXT,
    city TEXT,
    state TEXT,
    zip_code TEXT,
    address1 TEXT,
    address2 TEXT,
    phone TEXT,
    full_time_employees INTEGER,

    -- ===== PRICE DATA =====
    current_price REAL,
    previous_close REAL,
    open_price REAL,
    day_high REAL,
    day_low REAL,
    regular_market_price REAL,

    -- ===== 52 WEEK DATA =====
    fifty_two_week_high REAL,
    fifty_two_week_low REAL,
    fifty_two_week_change REAL,
    fifty_two_week_change_percent REAL,

    -- ===== MOVING AVERAGES =====
    fifty_day_average REAL,
    fifty_day_average_change REAL,
    fifty_day_average_change_percent REAL,
    two_hundred_day_average REAL,
    two_hundred_day_average_change REAL,
    two_hundred_day_average_change_percent REAL,

    -- ===== MARKET CAP & VALUATION =====
    market_cap REAL,
    enterprise_value REAL,
    shares_outstanding INTEGER,
    float_shares INTEGER,
    implied_shares_outstanding INTEGER,

    -- ===== VALUATION RATIOS =====
    pe_ratio REAL,                  -- Trailing P/E
    forward_pe REAL,
    peg_ratio REAL,
    pb_ratio REAL,                  -- Price to Book
    price_to_sales REAL,
    enterprise_to_revenue REAL,
    enterprise_to_ebitda REAL,

    -- ===== PROFITABILITY METRICS =====
    gross_margins REAL,
    operating_margins REAL,
    profit_margins REAL,            -- Net profit margin
    ebitda_margins REAL,

    -- ===== RETURNS =====
    roe REAL,                       -- Return on Equity
    roa REAL,                       -- Return on Assets
    roce REAL,                      -- Return on Capital Employed (calculated)

    -- ===== GROWTH RATES =====
    revenue_growth REAL,            -- YoY revenue growth
    earnings_growth REAL,           -- YoY earnings growth
    earnings_quarterly_growth REAL,
    sales_growth_yoy REAL,          -- Duplicate for compatibility
    profit_growth_yoy REAL,

    -- ===== EARNINGS PER SHARE =====
    eps REAL,                       -- Trailing EPS
    trailing_eps REAL,
    forward_eps REAL,
    eps_current_year REAL,
    eps_forward REAL,

    -- ===== DIVIDENDS =====
    dividend_rate REAL,
    dividend_yield REAL,
    payout_ratio REAL,
    five_year_avg_dividend_yield REAL,
    trailing_annual_dividend_rate REAL,
    trailing_annual_dividend_yield REAL,
    ex_dividend_date INTEGER,
    last_dividend_value REAL,
    last_dividend_date INTEGER,

    -- ===== REVENUE & INCOME =====
    total_revenue REAL,
    revenue_per_share REAL,
    ebitda REAL,
    gross_profits REAL,
    net_income_to_common REAL,
    total_cash REAL,
    total_cash_per_share REAL,

    -- ===== BALANCE SHEET =====
    total_assets REAL,
    total_liabilities REAL,
    total_debt REAL,
    net_debt REAL,
    book_value REAL,

    -- ===== CASH FLOW =====
    operating_cashflow REAL,
    free_cashflow REAL,

    -- ===== FINANCIAL HEALTH RATIOS =====
    debt_to_equity REAL,
    current_ratio REAL,
    quick_ratio REAL,
    interest_coverage REAL,

    -- ===== ANALYST RECOMMENDATIONS =====
    target_high_price REAL,
    target_low_price REAL,
    target_mean_price REAL,
    target_median_price REAL,
    recommendation_mean REAL,
    recommendation_key TEXT,
    number_of_analyst_opinions INTEGER,

    -- ===== OWNERSHIP =====
    held_percent_insiders REAL,     -- Promoter holding
    held_percent_institutions REAL, -- Institutional ownership
    shares_percent_shares_out REAL,
    shares_short REAL,
    short_ratio REAL,
    short_percent_of_float REAL,

    -- ===== VOLUME & LIQUIDITY =====
    volume INTEGER,
    average_volume INTEGER,
    average_volume_10days INTEGER,
    average_daily_volume_10day INTEGER,
    average_daily_volume_3month INTEGER,

    -- ===== TRADING METRICS =====
    beta REAL,
    bid REAL,
    ask REAL,
    bid_size INTEGER,
    ask_size INTEGER,

    -- ===== RISK SCORES =====
    audit_risk INTEGER,
    board_risk INTEGER,
    compensation_risk INTEGER,
    shareholder_rights_risk INTEGER,
    overall_risk INTEGER,

    -- ===== FISCAL DATES =====
    last_fiscal_year_end INTEGER,
    next_fiscal_year_end INTEGER,
    most_recent_quarter INTEGER,

    -- ===== METADATA =====
    exchange_timezone_name TEXT,
    exchange_timezone_short_name TEXT,
    gmt_offset_milliseconds INTEGER,
    quote_type TEXT,
    first_trade_date_milliseconds INTEGER,

    -- ===== DATA QUALITY =====
    last_updated TIMESTAMP,
    data_quality_score REAL,       -- 0-1 score based on field completeness
    data_source TEXT,               -- "yfinance"

    UNIQUE(symbol)
);

-- Indexes for faster querying
CREATE INDEX IF NOT EXISTS idx_enhanced_sector ON stocks_enhanced(sector);
CREATE INDEX IF NOT EXISTS idx_enhanced_market_cap ON stocks_enhanced(market_cap);
CREATE INDEX IF NOT EXISTS idx_enhanced_pe_ratio ON stocks_enhanced(pe_ratio);
CREATE INDEX IF NOT EXISTS idx_enhanced_dividend_yield ON stocks_enhanced(dividend_yield);
CREATE INDEX IF NOT EXISTS idx_enhanced_roe ON stocks_enhanced(roe);
CREATE INDEX IF NOT EXISTS idx_enhanced_debt_to_equity ON stocks_enhanced(debt_to_equity);
CREATE INDEX IF NOT EXISTS idx_enhanced_revenue_growth ON stocks_enhanced(revenue_growth);
CREATE INDEX IF NOT EXISTS idx_enhanced_last_updated ON stocks_enhanced(last_updated);

-- View for commonly used fields (for backwards compatibility)
CREATE VIEW IF NOT EXISTS stocks AS
SELECT
    symbol,
    company_name,
    sector,
    industry,
    current_price,
    market_cap,
    pe_ratio,
    pb_ratio,
    price_to_sales,
    dividend_yield,
    roe,
    roa as roce,  -- Approximate
    operating_margins as operating_margin,
    profit_margins as net_profit_margin,
    ebitda_margins as ebitda_margin,
    revenue_growth as sales_growth_yoy,
    earnings_growth as profit_growth_yoy,
    earnings_quarterly_growth as eps_growth_yoy,
    debt_to_equity,
    current_ratio,
    interest_coverage,
    held_percent_insiders as promoter_holding,
    held_percent_institutions as fii_holding,
    0 as dii_holding,  -- Not available
    0 as public_holding,  -- Calculated
    total_revenue,
    0 as operating_expenses,  -- Not directly available
    0 as total_expenses,      -- Not directly available
    ebitda,
    net_income_to_common as net_profit,
    total_assets,
    total_liabilities,
    book_value,
    eps,
    0 as face_value,  -- Not available
    exchange,
    last_updated,
    data_quality_score
FROM stocks_enhanced;
