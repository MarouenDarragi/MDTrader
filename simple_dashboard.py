"""
Simple Trading Dashboard
Real-time visualization of KuCoin + Gemini trading system
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Add core to path
sys.path.insert(0, str(Path(__file__).parent))

from core.kucoin_spot import KuCoinSpotClient
from core.gemini_brain import GeminiTradingBrain


# Page configuration
st.set_page_config(
    page_title="KuCoin + Gemini Trading Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def get_kucoin_client():
    """Get cached KuCoin client"""
    load_dotenv()
    return KuCoinSpotClient(is_sandbox=os.getenv('USE_SANDBOX', 'true') == 'true')


@st.cache_resource
def get_gemini_brain():
    """Get cached Gemini brain"""
    load_dotenv()
    if not os.getenv('GEMINI_API_KEY'):
        return None
    return GeminiTradingBrain()


def display_header():
    """Display header section"""
    st.title("📊 KuCoin Spot + Gemini Trading System")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Mode",
            value="SANDBOX" if os.getenv('USE_SANDBOX', 'true') == 'true' else "LIVE",
            delta="Testing" if os.getenv('USE_SANDBOX', 'true') == 'true' else "Real Money"
        )

    with col2:
        st.metric(
            label="AI Model",
            value="Gemini Flash 2.5",
            delta="FREE Tier"
        )

    with col3:
        st.metric(
            label="Capital",
            value=f"${float(os.getenv('INITIAL_CAPITAL', 10000)):,.0f}",
            delta="USDT"
        )

    with col4:
        st.metric(
            label="Market",
            value="SPOT",
            delta="No Leverage"
        )

    st.markdown("---")


def display_market_data(symbol: str, kucoin_client):
    """Display real-time market data"""

    st.subheader(f"📈 Market Data: {symbol}")

    # Fetch real market data
    with st.spinner(f"Fetching data for {symbol}..."):
        market_data = kucoin_client.get_market_data(symbol, lookback_candles=100)

    if not market_data or not market_data.get('current_price'):
        st.error(f"Failed to fetch market data for {symbol}")
        return None

    # Display current stats
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Current Price",
            f"${market_data['current_price']:,.2f}",
            f"{market_data['change_24h']*100:+.2f}%"
        )

    with col2:
        st.metric(
            "24h High",
            f"${market_data['high_24h']:,.2f}"
        )

    with col3:
        st.metric(
            "24h Low",
            f"${market_data['low_24h']:,.2f}"
        )

    with col4:
        st.metric(
            "24h Volume",
            f"${market_data['volume_24h']:,.0f}"
        )

    with col5:
        st.metric(
            "Spread",
            f"{market_data['spread']:.4f}%"
        )

    return market_data


def display_candlestick_chart(market_data):
    """Display candlestick chart"""

    if market_data.get('klines') is None or len(market_data['klines']) == 0:
        st.warning("No candlestick data available")
        return

    df = market_data['klines']

    # Create candlestick chart
    fig = go.Figure(data=[go.Candlestick(
        x=df.index,
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name=market_data['symbol']
    )])

    # Add volume bar chart
    fig.add_trace(go.Bar(
        x=df.index,
        y=df['volume'],
        name='Volume',
        yaxis='y2',
        marker=dict(color='rgba(100, 100, 100, 0.3)')
    ))

    # Update layout
    fig.update_layout(
        title=f"{market_data['symbol']} - 15min Candles",
        yaxis_title='Price (USDT)',
        yaxis2=dict(
            title='Volume',
            overlaying='y',
            side='right'
        ),
        xaxis_rangeslider_visible=False,
        height=500,
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)


def display_order_book(market_data):
    """Display order book visualization"""

    st.subheader("📖 Order Book")

    order_book = market_data.get('order_book', {})

    if not order_book.get('bids') or not order_book.get('asks'):
        st.warning("No order book data available")
        return

    col1, col2 = st.columns(2)

    # Bids (buy orders)
    with col1:
        st.markdown("**🟢 Bids (Buy Orders)**")
        bids_df = pd.DataFrame(
            order_book['bids'][:10],
            columns=['Price', 'Amount']
        )
        bids_df['Price'] = bids_df['Price'].astype(float)
        bids_df['Amount'] = bids_df['Amount'].astype(float)
        bids_df['Total'] = (bids_df['Price'] * bids_df['Amount']).round(2)
        st.dataframe(bids_df, use_container_width=True, hide_index=True)

    # Asks (sell orders)
    with col2:
        st.markdown("**🔴 Asks (Sell Orders)**")
        asks_df = pd.DataFrame(
            order_book['asks'][:10],
            columns=['Price', 'Amount']
        )
        asks_df['Price'] = asks_df['Price'].astype(float)
        asks_df['Amount'] = asks_df['Amount'].astype(float)
        asks_df['Total'] = (asks_df['Price'] * asks_df['Amount']).round(2)
        st.dataframe(asks_df, use_container_width=True, hide_index=True)

    # Order book depth visualization
    fig = go.Figure()

    # Bids
    bid_prices = [float(b[0]) for b in order_book['bids'][:20]]
    bid_amounts = [float(b[1]) for b in order_book['bids'][:20]]
    bid_cumulative = pd.Series(bid_amounts).cumsum().tolist()

    fig.add_trace(go.Scatter(
        x=bid_prices,
        y=bid_cumulative,
        fill='tozeroy',
        name='Bids',
        line=dict(color='green')
    ))

    # Asks
    ask_prices = [float(a[0]) for a in order_book['asks'][:20]]
    ask_amounts = [float(a[1]) for a in order_book['asks'][:20]]
    ask_cumulative = pd.Series(ask_amounts).cumsum().tolist()

    fig.add_trace(go.Scatter(
        x=ask_prices,
        y=ask_cumulative,
        fill='tozeroy',
        name='Asks',
        line=dict(color='red')
    ))

    fig.update_layout(
        title="Order Book Depth",
        xaxis_title="Price (USDT)",
        yaxis_title="Cumulative Amount",
        height=400,
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)


def display_gemini_analysis(market_data, gemini_brain):
    """Display Gemini AI analysis"""

    st.subheader("🧠 Gemini AI Analysis")

    if not gemini_brain:
        st.error("Gemini API key not configured. Set GEMINI_API_KEY in your .env file")
        return

    if st.button("🔍 Analyze with Gemini", type="primary"):
        with st.spinner("Analyzing market patterns with Gemini..."):
            try:
                # Get AI decision
                decision = gemini_brain.analyze_and_decide(
                    market_data,
                    capital=float(os.getenv('INITIAL_CAPITAL', 10000)),
                    open_positions=0
                )

                if decision and decision.get('decision'):
                    # Display analysis
                    st.markdown("### 📊 Market Analysis")

                    analysis = decision['analysis']

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric(
                            "Market Structure",
                            analysis.get('market_structure', 'Unknown').upper()
                        )

                    with col2:
                        st.metric(
                            "Order Book Pressure",
                            analysis.get('order_book_pressure', 'Unknown').upper()
                        )

                    with col3:
                        patterns = analysis.get('patterns_detected', [])
                        st.metric(
                            "Patterns Detected",
                            len(patterns)
                        )

                    # Display patterns
                    if patterns:
                        st.markdown("**Detected Patterns:**")
                        for pattern in patterns:
                            st.markdown(f"- {pattern}")

                    # Display decision
                    st.markdown("### 🎯 Trading Decision")

                    dec = decision['decision']

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        action_color = {
                            'BUY': '🟢',
                            'SELL': '🔴',
                            'HOLD': '⚪'
                        }.get(dec['action'], '⚪')

                        st.metric(
                            "Action",
                            f"{action_color} {dec['action']}"
                        )

                    with col2:
                        confidence = dec['confidence']
                        st.metric(
                            "Confidence",
                            f"{confidence}%",
                            delta="High" if confidence > 70 else "Low"
                        )

                    with col3:
                        if dec['action'] != 'HOLD':
                            rr = decision['risk_metrics']['risk_reward_ratio']
                            st.metric(
                                "Risk/Reward",
                                f"{rr:.2f}"
                            )

                    # Display reasoning
                    st.markdown("**Reasoning:**")
                    st.info(dec['reasoning'])

                    # Execution plan (if not HOLD)
                    if dec['action'] != 'HOLD':
                        st.markdown("### 💰 Execution Plan")

                        exec_plan = decision['execution']

                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Entry Price", f"${exec_plan['entry_price']:,.2f}")

                        with col2:
                            st.metric("Position Size", f"${exec_plan['position_size_usdt']:,.2f}")

                        with col3:
                            st.metric("Stop Loss", f"${exec_plan['stop_loss']:,.2f}")

                        with col4:
                            tp_str = ', '.join([f"${tp:,.2f}" for tp in exec_plan['take_profit'][:2]])
                            st.metric("Take Profit", tp_str)

                else:
                    st.error("Failed to get analysis from Gemini")

            except Exception as e:
                st.error(f"Error during analysis: {e}")


def main():
    """Main dashboard function"""

    # Load environment
    load_dotenv()

    # Display header
    display_header()

    # Sidebar
    st.sidebar.title("⚙️ Settings")

    # Symbol selection
    symbols = ['BTC-USDT', 'ETH-USDT', 'SOL-USDT', 'BNB-USDT', 'ADA-USDT']
    selected_symbol = st.sidebar.selectbox("Select Trading Pair", symbols)

    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_resource.clear()

    # Auto-refresh
    auto_refresh = st.sidebar.checkbox("Auto-refresh (30s)", value=False)
    if auto_refresh:
        import time
        time.sleep(30)
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 Info")
    st.sidebar.info("""
    **KuCoin + Gemini Trading System**

    - Market: SPOT only
    - AI: Gemini Flash 2.5
    - Pattern Discovery
    - Real-time Data
    - Autonomous Trading
    """)

    # Get clients
    kucoin_client = get_kucoin_client()
    gemini_brain = get_gemini_brain()

    # Display market data
    market_data = display_market_data(selected_symbol, kucoin_client)

    if not market_data:
        return

    # Display candlestick chart
    display_candlestick_chart(market_data)

    st.markdown("---")

    # Display order book
    display_order_book(market_data)

    st.markdown("---")

    # Display Gemini analysis
    display_gemini_analysis(market_data, gemini_brain)


if __name__ == "__main__":
    main()
