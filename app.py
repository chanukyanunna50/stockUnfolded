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

        search_clicked = st.button("🔍 Search", use_container_width=True)

        st.markdown("---")

        # Popular stocks
        st.subheader("Popular Stocks")
        popular_stocks = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]
        for stock in popular_stocks:
            if st.button(stock, use_container_width=True):
                symbol_input = stock
                search_clicked = True

        st.markdown("---")
        st.caption("v1.0.0 | Built with Streamlit")

    # Main content
    st.title("🔍 Indian Stock Research Dashboard")

    # Handle search
    if search_clicked and symbol_input:
        with st.spinner(f"Fetching data for {symbol_input}..."):
            exchange_code = "NS" if exchange == "NSE" else "BO"
            fetcher = StockDataFetcher()
            stock_info = fetcher.get_stock_info(f"{symbol_input}.{exchange_code}")

            if stock_info:
                st.session_state.selected_stock = stock_info
                st.session_state.symbol = f"{symbol_input}.{exchange_code}"
            else:
                st.error(f"❌ No data found for {symbol_input} on {exchange}")
                return

    # Display stock data if available
    if st.session_state.selected_stock:
        display_stock_dashboard(st.session_state.selected_stock, st.session_state.symbol)
    else:
        # Welcome screen
        st.info("👈 Enter a stock symbol in the sidebar to get started")

        st.markdown("""
        ## Welcome to StockUnfolded

        ### Features
        - 📊 **Financial Data**: Earnings, balance sheets, cash flow
        - 📄 **PDF Analysis**: Extract insights from annual reports
        - 🤖 **AI Insights**: LLM-powered analysis (when configured)
        - 📈 **Visualizations**: Interactive charts and trends

        ### How to Use
        1. Enter a stock symbol (e.g., RELIANCE, TCS) in the sidebar
        2. Select the exchange (NSE or BSE)
        3. Click Search to view financial data and analysis

        ### Data Sources
        - Financial data from Yahoo Finance
        - Annual reports from NSE/BSE filings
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
        st.metric("P/E Ratio", f"{stock_info['pe_ratio']:.2f}")

    with col4:
        st.metric("Dividend Yield", f"{stock_info['dividend_yield']*100:.2f}%")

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
            st.dataframe(df, use_container_width=True)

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
            st.warning("No financial data available")


def display_reports():
    """Display annual reports section"""
    st.subheader("Annual Reports & Analysis")

    st.info("📄 Upload an annual report PDF to extract management discussions and future plans")

    uploaded_file = st.file_uploader("Upload Annual Report PDF", type=['pdf'])

    if uploaded_file:
        with st.spinner("Processing PDF..."):
            # Save uploaded file temporarily
            import tempfile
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
                st.warning("Could not find Management Discussion section in the PDF")

            # Cleanup
            import os
            os.remove(tmp_path)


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

        st.plotly_chart(fig, use_container_width=True)

        # Volume chart
        fig_vol = go.Figure(data=[go.Bar(x=hist_data.index, y=hist_data['Volume'])])
        fig_vol.update_layout(
            title="Volume",
            xaxis_title="Date",
            yaxis_title="Volume",
            height=300
        )

        st.plotly_chart(fig_vol, use_container_width=True)
    else:
        st.warning("No price data available")


if __name__ == "__main__":
    main()
