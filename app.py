"""
StockUnfolded - Indian Stock Research App
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Import our modules
from data_ingestion import StockDataFetcher, get_stock_data
from pdf_processor import AnnualReportProcessor
from llm_analyzer import QueryAnalyzer
import config

# Page configuration
st.set_page_config(
    page_title="StockUnfolded - Indian Stock Research",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'selected_stock' not in st.session_state:
    st.session_state.selected_stock = None
if 'last_updated' not in st.session_state:
    st.session_state.last_updated = None


def main():
    """Main application"""

    # Sidebar
    with st.sidebar:
        st.title("📈 StockUnfolded")
        st.markdown("---")

        # Stock search
        st.subheader("Search Stock")
        symbol_input = st.text_input(
            "Enter Stock Symbol",
            placeholder="e.g., RELIANCE, TCS, INFY",
            help="Enter NSE/BSE stock symbol"
        )

        exchange = st.selectbox(
            "Exchange",
            ["NSE", "BSE"],
            help="Select stock exchange"
        )

        search_clicked = st.button("🔍 Search", width="stretch")

        st.markdown("---")

        # Popular stocks
        st.subheader("Popular Stocks")
        popular_stocks = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]
        for stock in popular_stocks:
            if st.button(stock, width="stretch", key=f"pop_{stock}"):
                st.session_state.symbol_to_search = stock
                st.rerun()

        st.markdown("---")

        # Data freshness info
        if st.session_state.last_updated:
            st.caption(f"📅 Last Updated: {st.session_state.last_updated.strftime('%Y-%m-%d %H:%M:%S')}")
        st.caption("⚠️ Data delayed 15-20 mins")
        st.caption("v1.1.0 | Built with Streamlit")

    # Main content
    st.title("🔍 Indian Stock Research Dashboard")

    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📊 Stock Search", "💎 DSIJ Data", "📜 Query History"])

    with tab1:
        # Check if we have a symbol to search from popular stocks
        if 'symbol_to_search' in st.session_state:
            symbol_input = st.session_state.symbol_to_search
            search_clicked = True
            del st.session_state.symbol_to_search

        # Handle search
        if search_clicked and symbol_input:
            with st.spinner(f"Fetching data for {symbol_input}..."):
                exchange_code = "NS" if exchange == "NSE" else "BO"
                fetcher = StockDataFetcher()
                stock_info = fetcher.get_stock_info(f"{symbol_input}.{exchange_code}")

                if stock_info:
                    st.session_state.selected_stock = stock_info
                    st.session_state.symbol = f"{symbol_input}.{exchange_code}"
                    st.session_state.last_updated = datetime.now()
                else:
                    st.error(f"❌ **Could not fetch data for {symbol_input}**")
                    st.warning("""
                    **Possible reasons:**
                    - Stock symbol might be incorrect
                    - Stock might not be listed on {exchange}
                    - Yahoo Finance API might be temporarily unavailable
                    - Try searching with the full NSE symbol (e.g., RELIANCE.NS)
                    """.format(exchange=exchange))
                    return

        # Display stock data if available
        if st.session_state.selected_stock:
            display_stock_dashboard(st.session_state.selected_stock, st.session_state.symbol)
        else:
            # Welcome screen with NL Query
            display_welcome_screen()

    with tab2:
        # DSIJ Data Query Interface
        display_dsij_query_interface()

    with tab3:
        # Query history view
        display_query_history()


def display_welcome_screen():
    """Display welcome screen with natural language query"""

    st.info("👈 Enter a stock symbol in the sidebar to get started")

    # Natural Language Query Section
    st.markdown("---")
    st.subheader("🤖 Ask in Natural Language")

    # Check if LLM is configured
    analyzer = QueryAnalyzer()
    if not analyzer.is_available():
        st.warning("""
        ⚠️ **AI Query Feature Not Configured**

        To use natural language queries, add your Groq API key to `.env`:
        ```
        GROQ_API_KEY=your-key-here
        ```
        Get a free API key at: https://console.groq.com
        """)

    query_text = st.text_area(
        "Ask your question in plain English",
        placeholder="Examples:\n- Show me banking stocks\n- Find tech companies with good PE ratio\n- What are the top pharma stocks?\n- Tell me about Reliance",
        height=100
    )

    if st.button("🔍 Analyze Query", type="primary"):
        if not query_text.strip():
            st.warning("Please enter a query")
        elif not analyzer.is_available():
            st.error("LLM not configured. Add GROQ_API_KEY to .env file")
        else:
            with st.spinner("Analyzing your query..."):
                result = analyzer.parse_query(query_text)

                if result.get('error'):
                    st.error(f"❌ **Could not process query**")
                    st.write(result['error'])
                    if result.get('explanation'):
                        st.info(f"💡 {result['explanation']}")
                else:
                    st.success("✅ Query understood!")
                    st.write(f"**Interpretation:** {result.get('explanation', 'N/A')}")

                    # Show sector and criteria
                    if result.get('sector'):
                        st.write(f"**Sector:** {result['sector']}")

                    if result.get('criteria'):
                        st.write("**Screening Criteria:**")
                        for key, value in result['criteria'].items():
                            if value:
                                st.write(f"- {key}: {value}")

                    # Screen stocks with live data from Yahoo Finance
                    with st.spinner("🔍 Fetching live data from Yahoo Finance..."):
                        stocks, error = analyzer.screen_stocks(result, user_query=query_text)

                    if not stocks:
                        if error:
                            st.error(f"❌ {error}")
                        else:
                            st.warning("No stocks match your criteria. Try adjusting your filters.")
                    else:
                        st.success(f"✅ Found {len(stocks)} matching stocks")
                        if error:  # Warning about some stocks failing
                            st.warning(error)

                        # Display results in a table
                        import pandas as pd

                        # Initialize column preferences in session state
                        if 'display_columns' not in st.session_state:
                            st.session_state.display_columns = [
                                'symbol', 'company_name', 'current_price',
                                'market_cap', 'pe_ratio', 'dividend_yield'
                            ]

                        # Available columns with display names
                        available_columns = {
                            'symbol': 'Symbol',
                            'company_name': 'Company Name',
                            'current_price': 'Current Price (₹)',
                            'market_cap': 'Market Cap (Cr)',
                            'pe_ratio': 'P/E Ratio',
                            'forward_pe': 'Forward P/E',
                            'pb_ratio': 'P/B Ratio',
                            'price_to_sales': 'Price to Sales',
                            'dividend_yield': 'Dividend Yield (%)',
                            'dividend_rate': 'Dividend Rate (₹)',
                            'roe': 'ROE (%)',
                            'roa': 'ROA (%)',
                            'roce': 'ROCE (%)',
                            'debt_to_equity': 'Debt to Equity',
                            'current_ratio': 'Current Ratio',
                            'quick_ratio': 'Quick Ratio',
                            'gross_margins': 'Gross Margin (%)',
                            'operating_margins': 'Operating Margin (%)',
                            'profit_margins': 'Profit Margin (%)',
                            'ebitda_margins': 'EBITDA Margin (%)',
                            'revenue_growth': 'Revenue Growth (%)',
                            'earnings_growth': 'Earnings Growth (%)',
                            'sales_growth_yoy': 'Sales Growth YoY (%)',
                            'profit_growth_yoy': 'Profit Growth YoY (%)',
                            'eps': 'EPS (₹)',
                            'trailing_eps': 'Trailing EPS (₹)',
                            'forward_eps': 'Forward EPS (₹)',
                            'beta': 'Beta',
                            'fifty_two_week_high': '52W High (₹)',
                            'fifty_two_week_low': '52W Low (₹)',
                            'held_percent_insiders': 'Promoter Holding (%)',
                            'held_percent_institutions': 'Institutional Holding (%)',
                            'enterprise_value': 'Enterprise Value (Cr)',
                            'total_revenue': 'Revenue (Cr)',
                            'total_debt': 'Total Debt (Cr)',
                            'free_cashflow': 'Free Cash Flow (Cr)',
                            'book_value': 'Book Value (₹)',
                            'target_mean_price': 'Target Price (₹)',
                            'recommendation_key': 'Analyst Rating'
                        }

                        # Column selector with gear icon
                        with st.expander("⚙️ Customize Columns", expanded=False):
                            selected_columns = st.multiselect(
                                "Select columns to display:",
                                options=list(available_columns.keys()),
                                default=st.session_state.display_columns,
                                format_func=lambda x: available_columns[x],
                                help="Choose which fields you want to see in the results table"
                            )

                            if selected_columns:
                                st.session_state.display_columns = selected_columns

                            # Quick presets
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                if st.button("📊 Default View"):
                                    st.session_state.display_columns = [
                                        'symbol', 'company_name', 'current_price',
                                        'market_cap', 'pe_ratio', 'dividend_yield'
                                    ]
                                    st.rerun()
                            with col2:
                                if st.button("💰 Valuation View"):
                                    st.session_state.display_columns = [
                                        'symbol', 'company_name', 'pe_ratio', 'pb_ratio',
                                        'price_to_sales', 'dividend_yield', 'market_cap'
                                    ]
                                    st.rerun()
                            with col3:
                                if st.button("📈 Profitability View"):
                                    st.session_state.display_columns = [
                                        'symbol', 'company_name', 'roe', 'roce', 'roa',
                                        'profit_margins', 'operating_margins'
                                    ]
                                    st.rerun()
                            with col4:
                                if st.button("🚀 Growth View"):
                                    st.session_state.display_columns = [
                                        'symbol', 'company_name', 'revenue_growth',
                                        'earnings_growth', 'sales_growth_yoy', 'profit_growth_yoy'
                                    ]
                                    st.rerun()

                        # Build dataframe with selected columns
                        df = pd.DataFrame(stocks)

                        # Prepare display dataframe
                        display_df = pd.DataFrame()
                        for col in st.session_state.display_columns:
                            if col in df.columns:
                                if col == 'market_cap':
                                    display_df[available_columns[col]] = (df[col] / 10000000).round(2)
                                elif col == 'enterprise_value':
                                    display_df[available_columns[col]] = (df[col] / 10000000).round(2)
                                elif col == 'total_revenue':
                                    display_df[available_columns[col]] = (df[col] / 10000000).round(2)
                                elif col == 'total_debt':
                                    display_df[available_columns[col]] = (df[col] / 10000000).round(2)
                                elif col == 'free_cashflow':
                                    display_df[available_columns[col]] = (df[col] / 10000000).round(2)
                                elif col in ['dividend_yield', 'roe', 'roa', 'roce', 'gross_margins',
                                           'operating_margins', 'profit_margins', 'ebitda_margins',
                                           'revenue_growth', 'earnings_growth', 'sales_growth_yoy',
                                           'profit_growth_yoy', 'held_percent_insiders', 'held_percent_institutions']:
                                    display_df[available_columns[col]] = (df[col] * 100).round(2)
                                else:
                                    display_df[available_columns[col]] = df[col].round(2) if df[col].dtype in ['float64', 'float32'] else df[col]
                            else:
                                display_df[available_columns[col]] = "N/A"

                        st.dataframe(display_df, hide_index=True, use_container_width=True)

                        # Allow user to select a stock
                        st.markdown("---")
                        selected = st.selectbox(
                            "Select a stock to view detailed analysis",
                            options=df['symbol'].tolist(),
                            format_func=lambda x: f"{x} - {df[df['symbol']==x]['company_name'].iloc[0]}"
                        )
                        if st.button("📊 View Full Analysis", type="primary"):
                            st.session_state.symbol_to_search = selected
                            st.rerun()

    st.markdown("---")

    st.markdown("""
    ## Welcome to StockUnfolded

    ### Features
    - 📊 **Financial Data**: Earnings, balance sheets, cash flow
    - 📄 **PDF Analysis**: Extract insights from annual reports
    - 🤖 **AI Insights**: Natural language queries powered by Groq
    - 📈 **Visualizations**: Interactive charts and trends

    ### How to Use
    1. **Symbol Search**: Enter a stock symbol (e.g., RELIANCE, TCS) in the sidebar
    2. **Natural Language**: Ask questions in plain English above
    3. **Popular Stocks**: Click on quick links in the sidebar

    ### Data Sources
    - **Financial data** from Yahoo Finance (15-20 min delay)
    - **Annual reports** from NSE/BSE filings
    - **AI Analysis** powered by Groq LLM
    """)


def display_stock_dashboard(stock_info: dict, symbol: str):
    """Display stock dashboard"""

    # Header with key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Current Price", f"₹{stock_info['current_price']:.2f}")

    with col2:
        st.metric("Market Cap", f"₹{stock_info['market_cap']/10000000:.2f} Cr")

    with col3:
        st.metric("P/E Ratio (Forward)", f"{stock_info['pe_ratio']:.2f}")

    with col4:
        # FIX: Don't multiply by 100, yfinance already returns percentage
        dividend = stock_info['dividend_yield'] if stock_info['dividend_yield'] else 0
        st.metric("Dividend Yield", f"{dividend:.2f}%")

    st.markdown("---")

    # Tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "💰 Financials", "📄 Reports", "📈 Charts"])

    with tab1:
        display_overview(stock_info)

    with tab2:
        display_financials(symbol)

    with tab3:
        display_reports()

    with tab4:
        display_charts(symbol)


def display_overview(stock_info: dict):
    """Display stock overview"""
    st.subheader("Company Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Company Name:**", stock_info['company_name'])
        st.write("**Sector:**", stock_info['sector'])
        st.write("**Industry:**", stock_info['industry'])

    with col2:
        st.write("**52 Week High:**", f"₹{stock_info['52week_high']:.2f}")
        st.write("**52 Week Low:**", f"₹{stock_info['52week_low']:.2f}")
        st.write("**Book Value:**", f"₹{stock_info['book_value']:.2f}")

    # Data source disclaimer
    st.info("ℹ️ **Data Source**: Yahoo Finance API. P/E shown is Forward P/E. Data may be delayed by 15-20 minutes.")


def display_financials(symbol: str):
    """Display financial statements"""
    st.subheader("Financial Statements")

    fetcher = StockDataFetcher()

    # Financial statement selector
    statement = st.selectbox(
        "Select Statement",
        ["Income Statement", "Balance Sheet", "Cash Flow"]
    )

    period = st.radio("Period", ["Annual", "Quarterly"], horizontal=True)

    with st.spinner("Loading financial data..."):
        if statement == "Income Statement":
            df = fetcher.get_financials(symbol, period.lower())
        elif statement == "Balance Sheet":
            df = fetcher.get_balance_sheet(symbol, period.lower())
        else:
            df = fetcher.get_cash_flow(symbol, period.lower())

        if df is not None and not df.empty:
            # Display as table
            st.dataframe(df, width=None)  # Fix: use width instead of use_container_width

            # Key ratios
            st.subheader("Key Ratios")
            ratios = fetcher.calculate_key_ratios(symbol)
            if ratios:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Current Ratio", f"{ratios.get('current_ratio', 0):.2f}")
                with col2:
                    st.metric("Debt/Equity", f"{ratios.get('debt_to_equity', 0):.2f}")
                with col3:
                    st.metric("Profit Margin", f"{ratios.get('profit_margin', 0):.2f}%")
        else:
            st.warning("⚠️ **No financial data available**")
            st.write("""
            **Possible reasons:**
            - Stock might not report to Yahoo Finance
            - Data not yet available for recent listings
            - Try checking the company's investor relations page directly
            """)


def display_reports():
    """Display annual reports section"""
    st.subheader("Annual Reports & Analysis")

    st.info("📄 Upload an annual report PDF to extract management discussions and future plans")

    uploaded_file = st.file_uploader("Upload Annual Report PDF", type=['pdf'])

    if uploaded_file:
        with st.spinner("Processing PDF..."):
            # Save uploaded file temporarily
            import tempfile
            import os

            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_path = tmp_file.name

                # Process PDF
                processor = AnnualReportProcessor()

                # Extract MD&A section
                md_text = processor.find_md_section(tmp_path)

                if md_text:
                    st.success("✅ Management Discussion extracted successfully!")

                    with st.expander("View Management Discussion & Analysis"):
                        st.text_area("MD&A Content", md_text, height=400)

                    # Extract key metrics
                    metrics = processor.extract_key_metrics(md_text)

                    st.subheader("Key Highlights")

                    if metrics['expansion_plans']:
                        st.write("**Expansion Plans:**")
                        for plan in metrics['expansion_plans'][:3]:
                            st.write(f"- {plan.strip()}")

                    if metrics['new_products']:
                        st.write("**New Products:**")
                        for product in metrics['new_products'][:3]:
                            st.write(f"- {product.strip()}")
                else:
                    st.warning("⚠️ **Could not find Management Discussion section**")
                    st.write("""
                    **Tips:**
                    - Ensure the PDF is a standard annual report
                    - Some PDFs may have text as images (not extractable)
                    - Try a different annual report or year
                    """)

                # Cleanup
                os.remove(tmp_path)

            except Exception as e:
                st.error(f"❌ **Error processing PDF**: {str(e)}")


def display_charts(symbol: str):
    """Display price charts"""
    st.subheader("Price Chart")

    period = st.selectbox(
        "Time Period",
        ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
        index=3
    )

    fetcher = StockDataFetcher()
    hist_data = fetcher.get_historical_prices(symbol, period)

    if hist_data is not None and not hist_data.empty:
        # Create candlestick chart
        fig = go.Figure(data=[go.Candlestick(
            x=hist_data.index,
            open=hist_data['Open'],
            high=hist_data['High'],
            low=hist_data['Low'],
            close=hist_data['Close']
        )])

        fig.update_layout(
            title=f"{symbol} Price Chart",
            xaxis_title="Date",
            yaxis_title="Price (₹)",
            height=500
        )

        st.plotly_chart(fig, width=None)  # Fix: use width instead of use_container_width

        # Volume chart
        fig_vol = go.Figure(data=[go.Bar(x=hist_data.index, y=hist_data['Volume'])])
        fig_vol.update_layout(
            title="Volume",
            xaxis_title="Date",
            yaxis_title="Volume",
            height=300
        )

        st.plotly_chart(fig_vol, width=None)  # Fix: use width instead of use_container_width
    else:
        st.warning("⚠️ **No price data available**")
        st.write("Historical price data could not be fetched. The stock might be newly listed or data unavailable.")


def display_query_history():
    """Display query history from the database"""
    from query_logger import get_query_logger
    import json

    st.header("📜 Query History")
    st.markdown("View all your past queries and their database interpretations")

    query_log = get_query_logger()

    # Get statistics
    stats = query_log.get_query_stats()

    # Display statistics in columns
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Queries", stats['total_queries'])
    with col2:
        st.metric("Success Rate", stats['success_rate'])
    with col3:
        st.metric("Failed Queries", stats['error_queries'])
    with col4:
        st.metric("Avg Response Time", f"{stats['avg_execution_time_ms']:.0f}ms")

    st.markdown("---")

    # Number of queries to show
    limit = st.slider("Number of recent queries to display", min_value=5, max_value=100, value=20, step=5)

    # Get recent queries
    queries = query_log.get_recent_queries(limit=limit)

    if not queries:
        st.info("📭 No queries logged yet. Make your first query in the Stock Search tab!")
        return

    # Display queries
    for i, query in enumerate(queries, 1):
        with st.expander(f"Query {i}: {query['user_query'][:60]}...", expanded=(i <= 3)):
            col1, col2 = st.columns([2, 1])

            with col1:
                st.markdown(f"**🕐 Timestamp:** {query['timestamp']}")
                st.markdown(f"**👤 Your Query:**")
                st.code(query['user_query'], language=None)

                # Groq interpretation
                if query['groq_response']:
                    try:
                        groq_data = json.loads(query['groq_response'])
                        st.markdown("**🤖 AI Interpretation:**")

                        if groq_data.get('explanation'):
                            st.info(groq_data['explanation'])

                        # Show parsed fields
                        parsed_col1, parsed_col2 = st.columns(2)
                        with parsed_col1:
                            if groq_data.get('symbols'):
                                st.markdown(f"**Symbols:** {', '.join(groq_data['symbols'])}")
                            if groq_data.get('sector'):
                                st.markdown(f"**Sector:** {groq_data['sector']}")
                        with parsed_col2:
                            if groq_data.get('sort_by'):
                                st.markdown(f"**Sort By:** {groq_data['sort_by']}")

                        # Show criteria
                        if groq_data.get('criteria'):
                            st.markdown("**Filtering Criteria:**")
                            criteria_text = []
                            for key, value in groq_data['criteria'].items():
                                if value is not None and value != 0:
                                    criteria_text.append(f"- {key}: {value}")
                            if criteria_text:
                                st.markdown("\n".join(criteria_text))

                    except:
                        st.code(query['groq_response'][:200], language="json")

            with col2:
                # Results summary
                st.metric("Results Found", query['results_count'])
                st.metric("Execution Time", f"{query['execution_time_ms']:.0f}ms")

                if query['error_message']:
                    st.error(f"❌ Error: {query['error_message'][:50]}...")

            # Database query description
            if query['database_query_description']:
                st.markdown("**💾 Database Query:**")
                st.code(query['database_query_description'], language=None)

            # Detailed filters (collapsible)
            if query['database_filters']:
                try:
                    db_filters = json.loads(query['database_filters'])
                    with st.expander("View Detailed Filters"):
                        st.json(db_filters)
                except:
                    pass

    st.markdown("---")

    # Export options
    st.subheader("📤 Export Query History")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Export to JSON"):
            output_file = query_log.export_to_json()
            st.success(f"✅ Exported to: {output_file}")
    with col2:
        if st.button("Export to CSV"):
            output_file = query_log.export_to_csv()
            st.success(f"✅ Exported to: {output_file}")


def display_dsij_query_interface():
    """Display DSIJ Data Query Interface with field reference"""

    st.header("💎 DSIJ DataBank Query Interface")
    st.markdown("Query **4,105 Indian companies** with comprehensive financial data from DSIJ")

    # Initialize session state for results
    if 'dsij_results' not in st.session_state:
        st.session_state.dsij_results = None
    if 'dsij_query_text' not in st.session_state:
        st.session_state.dsij_query_text = ""
    if 'dsij_applied_filters' not in st.session_state:
        st.session_state.dsij_applied_filters = []

    # Load DSIJ data
    try:
        dsij_df = pd.read_csv('archives/DSIJ/parsed_databank.csv')

        # Field reference section
        with st.expander("📋 Available Fields Reference - Click to view all queryable fields"):
            st.markdown("""
            **Company Information:**
            - BSE_Symbol, NSE_Symbol, Company_Name, Sector, Face_Value

            **Financial Performance (Audited Annual):**
            - Sales_Audited_Cr, NP_Audited_Cr (Net Profit), EPS_Rs, Book_Value_Rs
            - Capital_Equity_Cr, Dividend_Rs

            **Profitability Ratios:**
            - RONW_Pct (Return on Net Worth = ROE) - **100% coverage**
            - Debt_Equity_Ratio

            **Growth Metrics:**
            - Sales_Growth_Pct - **93% coverage**
            - NP_Growth_Pct (Net Profit Growth)

            **Ownership:**
            - Promoter_Pct (Promoter Holding) - **100% coverage**
            - Institutional_Pct (FII/DII Holding)
            - Pledged_Pct (Pledged shares)
            - No_Shareholders_000

            **Market Data:**
            - Market_Cap_Cr, Price_Rs, Trailing_PE
            - Week_52_High_Low, Enterprise_Value

            **Latest Quarter:**
            - Latest_Qtr_Sales_Cr, Latest_Qtr_NP_Cr

            **Year to Date:**
            - YTD_Sales_Cr, YTD_NP_Cr
            """)

            # Show actual column names
            st.markdown("**All Column Names:**")
            cols_display = ", ".join([f"`{col}`" for col in dsij_df.columns])
            st.markdown(cols_display)

        # Query input section
        st.markdown("---")
        st.subheader("🔍 Ask Your Question")

        # Example queries
        with st.expander("💡 Example Queries"):
            st.markdown("""
            - "Companies with RONW > 20% and Market Cap < 10000 Cr"
            - "Show me stocks with Promoter holding > 70% and Sales Growth > 15%"
            - "Find companies with zero debt and RONW > 15%"
            - "Pharma companies with Sales Growth > 20%"
            - "Top 20 companies by Market Cap in IT sector"
            - "Stocks with high dividend (> Rs 50) and low PE (< 20)"
            """)

        query_text = st.text_area(
            "Enter your query in natural language",
            placeholder="Example: Show me companies with RONW > 20%, Promoter holding > 60%, and Sales Growth > 15%",
            height=100,
            key="dsij_query"
        )

        col1, col2, col3 = st.columns([1, 1, 3])
        with col1:
            search_button = st.button("🔍 Search DSIJ Data", type="primary")
        with col2:
            if st.button("🗑️ Clear Results"):
                st.session_state.dsij_results = None
                st.session_state.dsij_query_text = ""
                st.session_state.dsij_applied_filters = []
                st.rerun()
        with col3:
            st.caption(f"📊 Searching across {len(dsij_df):,} companies")

        # Execute search and store in session state
        if search_button and query_text:
            with st.spinner("Analyzing query and searching DSIJ data..."):
                # Use improved filtering approach
                results, applied_filters = query_dsij_data(dsij_df, query_text)

                # Store results in session state
                st.session_state.dsij_results = results
                st.session_state.dsij_query_text = query_text
                st.session_state.dsij_applied_filters = applied_filters

        # Display results from session state (persists across reruns)
        if st.session_state.dsij_results is not None and len(st.session_state.dsij_results) > 0:
            results = st.session_state.dsij_results

            st.success(f"✅ Found **{len(results)}** stocks matching your criteria!")

            # Show what query was used
            if st.session_state.dsij_query_text:
                st.info(f"📝 Query: {st.session_state.dsij_query_text}")

            # Show applied filters in a clear format
            if st.session_state.dsij_applied_filters:
                with st.expander("🔍 Applied Filters (Click to see what criteria are being used)", expanded=True):
                    st.markdown("**Active filters on the results:**")
                    for i, filter_desc in enumerate(st.session_state.dsij_applied_filters, 1):
                        if "NOT AVAILABLE" in filter_desc:
                            st.markdown(f"{i}. ⚠️ {filter_desc}")
                        else:
                            st.markdown(f"{i}. ✅ {filter_desc}")

            # Display results with all fields
            st.markdown("---")
            st.subheader("📊 Results")

            # Column selector
            default_cols = ['NSE_Symbol', 'Company_Name', 'Market_Cap_Cr', 'RONW_Pct',
                           'Promoter_Pct', 'Sales_Growth_Pct', 'Debt_Equity_Ratio', 'Sector']

            available_cols = [col for col in default_cols if col in results.columns]

            selected_cols = st.multiselect(
                "Select columns to display",
                options=results.columns.tolist(),
                default=available_cols,
                key="dsij_cols"
            )

            if selected_cols:
                # Format numeric columns
                display_df = results[selected_cols].copy()

                # Format percentage columns
                pct_cols = [col for col in selected_cols if 'Pct' in col or 'Growth' in col]
                for col in pct_cols:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A")

                # Format currency columns
                curr_cols = [col for col in selected_cols if 'Cap' in col or 'Sales' in col or 'NP_' in col]
                for col in curr_cols:
                    if col in display_df.columns and 'Pct' not in col:
                        display_df[col] = display_df[col].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "N/A")

                st.dataframe(display_df, use_container_width=True, height=400)

                # Export options
                csv = results.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results (CSV)",
                    data=csv,
                    file_name=f"dsij_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

            # Detailed view for top results
            st.markdown("---")
            st.subheader("🔎 Detailed View - Top 5 Results")

            for i, (idx, stock) in enumerate(results.head(5).iterrows(), 1):
                with st.expander(f"{i}. {stock.get('NSE_Symbol', stock.get('BSE_Symbol', 'N/A'))} - {stock.get('Company_Name', 'N/A')}"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Market Cap", f"{stock.get('Market_Cap_Cr', 0):,.0f} Cr")
                        st.metric("Price", f"₹{stock.get('Price_Rs', 0):,.2f}")
                        st.metric("RONW (ROE)", f"{stock.get('RONW_Pct', 0):.1f}%")

                    with col2:
                        st.metric("Promoter %", f"{stock.get('Promoter_Pct', 0):.1f}%")
                        st.metric("Sales Growth", f"{stock.get('Sales_Growth_Pct', 0):.1f}%")
                        st.metric("Debt/Equity", f"{stock.get('Debt_Equity_Ratio', 0):.2f}")

                    with col3:
                        st.metric("PE Ratio", f"{stock.get('Trailing_PE', 0):.1f}")
                        st.metric("Dividend", f"₹{stock.get('Dividend_Rs', 0):.2f}")
                        st.metric("Sector", stock.get('Sector', 'N/A'))

                    # Show all fields
                    if st.checkbox(f"Show all {len(stock)} fields", key=f"show_all_{i}"):
                        st.json(stock.to_dict())

        elif st.session_state.dsij_results is not None and len(st.session_state.dsij_results) == 0:
            st.warning("No stocks found matching your criteria. Try broader filters.")

    except FileNotFoundError:
        st.error("❌ DSIJ data file not found. Please ensure 'archives/DSIJ/parsed_databank.csv' exists.")
    except Exception as e:
        st.error(f"❌ Error loading DSIJ data: {e}")


def query_dsij_data(df, query_text):
    """Query DSIJ data based on natural language with improved pattern matching"""
    import re

    # Convert to numeric for filtering
    numeric_cols = ['Market_Cap_Cr', 'RONW_Pct', 'Promoter_Pct', 'Sales_Growth_Pct',
                    'NP_Growth_Pct', 'Debt_Equity_Ratio', 'Trailing_PE', 'Dividend_Rs']

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    filtered = df.copy()
    applied_filters = []  # Track what filters are applied

    # Market cap filter - handle "less than", "below", "<"
    if match := re.search(r'market cap.*?(?:less than|below|<)\s*(\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[filtered['Market_Cap_Cr'] < threshold]
        applied_filters.append(f"Market Cap < {threshold:,.0f} Cr")
    elif match := re.search(r'market cap.*?(?:more than|above|greater than|>)\s*(\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[filtered['Market_Cap_Cr'] > threshold]
        applied_filters.append(f"Market Cap > {threshold:,.0f} Cr")

    # RONW/ROE filter - handle "atleast", "at least", "minimum", ">", ">="
    if match := re.search(r'(?:ronw|roe).*?(?:atleast|at least|minimum|>=?)\s*(\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[(filtered['RONW_Pct'] >= threshold) & (filtered['RONW_Pct'].notna())]
        applied_filters.append(f"ROE >= {threshold}%")

    # ROCE filter (if available in data) - handle "atleast", "at least", "minimum", ">", ">="
    if 'ROCE_Pct' in df.columns or 'roce' in query_text.lower():
        if match := re.search(r'roce.*?(?:atleast|at least|minimum|>=?)\s*(\d+)', query_text, re.I):
            threshold = float(match.group(1))
            # ROCE might not be in DSIJ data, so we note it but can't filter
            if 'ROCE_Pct' in df.columns:
                filtered = filtered[(filtered['ROCE_Pct'] >= threshold) & (filtered['ROCE_Pct'].notna())]
                applied_filters.append(f"ROCE >= {threshold}%")
            else:
                applied_filters.append(f"ROCE >= {threshold}% (NOT AVAILABLE IN DSIJ DATA)")

    # Promoter holding - handle "more than", "above", "greater than", ">"
    if match := re.search(r'promoter.*?(?:more than|above|greater than|>|atleast|at least)\s*(\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[(filtered['Promoter_Pct'] > threshold) & (filtered['Promoter_Pct'].notna())]
        applied_filters.append(f"Promoter > {threshold}%")

    # Sales growth - handle "atleast", "at least", "minimum", ">", ">="
    if match := re.search(r'(?:sales )?growth.*?(?:atleast|at least|minimum|>=?)\s*(\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[(filtered['Sales_Growth_Pct'] >= threshold) & (filtered['Sales_Growth_Pct'].notna())]
        applied_filters.append(f"Sales Growth >= {threshold}%")

    # Operating margin - handle "atleast", "at least", "minimum", ">", ">="
    if 'Operating_Margin_Pct' in df.columns:
        if match := re.search(r'operating margin.*?(?:atleast|at least|minimum|>=?)\s*(\d+)', query_text, re.I):
            threshold = float(match.group(1))
            filtered = filtered[(filtered['Operating_Margin_Pct'] >= threshold) & (filtered['Operating_Margin_Pct'].notna())]
            applied_filters.append(f"Operating Margin >= {threshold}%")
    elif 'operating margin' in query_text.lower():
        applied_filters.append("Operating Margin (NOT AVAILABLE IN DSIJ DATA)")

    # Debt filter - handle "less than", "below", "<", "zero debt", "no debt"
    if 'zero debt' in query_text.lower() or 'no debt' in query_text.lower():
        filtered = filtered[(filtered['Debt_Equity_Ratio'] == 0) | (filtered['Debt_Equity_Ratio'].isna())]
        applied_filters.append("Zero Debt")
    elif match := re.search(r'debt.*?(?:less than|below|<)\s*(\d*\.?\d+)', query_text, re.I):
        threshold = float(match.group(1))
        filtered = filtered[(filtered['Debt_Equity_Ratio'] < threshold) | (filtered['Debt_Equity_Ratio'].isna())]
        applied_filters.append(f"Debt/Equity < {threshold}")

    # Dividend filter - handle "atleast", "at least", "minimum", ">", ">="
    if 'dividend' in query_text.lower() and 'Dividend_Rs' in df.columns:
        if match := re.search(r'dividend.*?(?:atleast|at least|minimum|>=?)\s*(\d+)', query_text, re.I):
            threshold = float(match.group(1))
            filtered = filtered[(filtered['Dividend_Rs'] >= threshold) & (filtered['Dividend_Rs'].notna())]
            applied_filters.append(f"Dividend >= ₹{threshold}")
        elif 'consistent' in query_text.lower():
            # Filter for companies that have non-zero dividends
            filtered = filtered[(filtered['Dividend_Rs'] > 0) & (filtered['Dividend_Rs'].notna())]
            applied_filters.append("Consistent Dividends (>0)")

    # Free cash flow - note if mentioned but not available
    if 'free cash flow' in query_text.lower() or 'fcf' in query_text.lower():
        applied_filters.append("Free Cash Flow (NOT AVAILABLE IN DSIJ DATA)")

    # Sector filter - use word boundaries to prevent partial matches
    # Map common keywords to DSIJ sector names
    sector_keywords = {
        r'\bfood\b': 'Food',
        r'\bbeverage\b': 'Beverage|Breweries',
        r'\bconsumer\s+goods\b': 'Consumer',
        r'\bfmcg\b': 'Consumer',
        r'\bpharma\b|\bpharmaceutical\b': 'Pharma',
        r'\bit\b|\binformation\s+technology\b|\bsoftware\b': 'IT',
        r'\bbank\b|\bbanking\b': 'Bank',
        r'\bauto\b|\bautomobile\b': 'Auto',
        r'\btextile\b': 'Textile',
        r'\bchemical\b': 'Chemical',
        r'\bsteel\b': 'Steel',
        r'\bcement\b': 'Cement',
        r'\binfrastructure\b': 'Infrastructure',
        r'\breal\s+estate\b': 'Real Estate'
    }

    for pattern, sector_name in sector_keywords.items():
        if re.search(pattern, query_text, re.I):
            filtered = filtered[filtered['Sector'].str.contains(sector_name, case=False, na=False)]
            applied_filters.append(f"Sector: {sector_name}")
            break  # Only apply first matching sector

    # Sort by RONW descending (best quality stocks first)
    filtered = filtered.sort_values('RONW_Pct', ascending=False, na_position='last')

    return filtered, applied_filters


if __name__ == "__main__":
    main()
