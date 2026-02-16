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
                        stocks, error = analyzer.screen_stocks(result)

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

                        df = pd.DataFrame(stocks)
                        df['market_cap_cr'] = (df['market_cap'] / 10000000).round(2)  # Convert to Crores
                        df['dividend_yield'] = (df['dividend_yield'] * 100).round(2)  # Convert to percentage

                        display_df = df[[
                            'symbol', 'company_name', 'current_price',
                            'market_cap_cr', 'pe_ratio', 'dividend_yield'
                        ]].copy()

                        display_df.columns = [
                            'Symbol', 'Company', 'Price (₹)',
                            'Market Cap (Cr)', 'P/E Ratio', 'Dividend Yield (%)'
                        ]

                        st.dataframe(display_df, hide_index=True)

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


if __name__ == "__main__":
    main()
