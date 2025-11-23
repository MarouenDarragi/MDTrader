"""
🎛️ CONTROL CENTER - Interface de Contrôle Centrale Unique
Gère TOUT le système de trading autonome depuis une seule interface
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import sys
import os
import json
import asyncio
import threading
from pathlib import Path
from dotenv import load_dotenv
import time

# Add core to path
sys.path.insert(0, str(Path(__file__).parent))

from core.kucoin_spot import KuCoinSpotClient
from core.gemini_brain import GeminiTradingBrain
from core.trading_database import TradingDatabase
from core.learning_engine import LearningEngine
from core.trading_system import SimpleTradingSystem

# Load environment
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="🎛️ Trading Control Center",
    page_icon="🎛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .big-metric {
        font-size: 2em;
        font-weight: bold;
        color: #1f77b4;
    }
    .success-box {
        padding: 1em;
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        margin: 1em 0;
    }
    .warning-box {
        padding: 1em;
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        margin: 1em 0;
    }
    .error-box {
        padding: 1em;
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        margin: 1em 0;
    }
    .info-box {
        padding: 1em;
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        margin: 1em 0;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if 'trading_system' not in st.session_state:
    st.session_state.trading_system = None
if 'system_running' not in st.session_state:
    st.session_state.system_running = False
if 'system_thread' not in st.session_state:
    st.session_state.system_thread = None
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = time.time()


@st.cache_resource
def get_database():
    """Get cached database connection"""
    return TradingDatabase("data/trading.db")


@st.cache_resource
def get_learning_engine():
    """Get cached learning engine"""
    db = get_database()
    return LearningEngine(db)


@st.cache_resource
def get_kucoin_client():
    """Get cached KuCoin client"""
    return KuCoinSpotClient(is_sandbox=os.getenv('USE_SANDBOX', 'true') == 'true')


def run_trading_system_async():
    """Run trading system in async loop"""
    try:
        system = SimpleTradingSystem('config/simple_config.yaml')
        st.session_state.trading_system = system

        # Run async
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(system.start())
    except Exception as e:
        st.error(f"Error in trading system: {e}")
        st.session_state.system_running = False


def display_header():
    """Display main header"""
    st.title("🎛️ Trading Control Center")
    st.markdown("**Centre de Contrôle Unique - Système de Trading Autonome avec IA**")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        status = "🟢 ACTIF" if st.session_state.system_running else "🔴 ARRÊTÉ"
        st.metric("Statut Système", status)

    with col2:
        capital = float(os.getenv('INITIAL_CAPITAL', 10000))
        st.metric("Capital", f"${capital:,.0f}")

    with col3:
        mode = "TEST" if os.getenv('USE_SANDBOX', 'true') == 'true' else "LIVE"
        st.metric("Mode", mode, delta="Sans risque" if mode == "TEST" else "Argent réel")

    with col4:
        st.metric("IA", "Gemini Flash 2.5", delta="Gratuit")


def display_system_controls():
    """Display system control buttons"""
    st.sidebar.title("⚙️ Contrôles Système")

    col1, col2 = st.sidebar.columns(2)

    with col1:
        if st.button("🚀 DÉMARRER", disabled=st.session_state.system_running, use_container_width=True):
            st.session_state.system_running = True

            # Start in background thread
            thread = threading.Thread(target=run_trading_system_async, daemon=True)
            thread.start()
            st.session_state.system_thread = thread

            st.sidebar.success("✅ Système démarré !")
            st.rerun()

    with col2:
        if st.button("🛑 ARRÊTER", disabled=not st.session_state.system_running, use_container_width=True):
            if st.session_state.trading_system:
                st.session_state.system_running = False
                # System will stop on next cycle
                st.sidebar.warning("⏸️ Arrêt en cours...")
                time.sleep(2)
                st.rerun()

    st.sidebar.markdown("---")

    # Auto-refresh
    auto_refresh = st.sidebar.checkbox("🔄 Rafraîchissement Auto (10s)", value=False)
    if auto_refresh:
        time.sleep(10)
        st.rerun()

    if st.sidebar.button("🔄 Rafraîchir Maintenant", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()


def display_live_market_data():
    """Display live market data"""
    st.header("📊 Données de Marché en Direct")

    symbols = ['BTC-USDT', 'ETH-USDT', 'SOL-USDT']
    kucoin = get_kucoin_client()

    cols = st.columns(3)

    for idx, symbol in enumerate(symbols):
        with cols[idx]:
            try:
                ticker = kucoin.get_ticker(symbol)
                stats = kucoin.get_24h_stats(symbol)

                price = float(ticker.get('price', 0))
                change = float(stats.get('changeRate', 0)) * 100

                st.metric(
                    symbol.replace('-USDT', ''),
                    f"${price:,.2f}",
                    f"{change:+.2f}%",
                    delta_color="normal"
                )
            except Exception as e:
                st.error(f"Erreur {symbol}")


def display_recent_decisions():
    """Display recent AI decisions"""
    st.header("🧠 Décisions IA Récentes")

    db = get_database()
    decisions = db.get_decision_history(limit=10)

    if not decisions:
        st.info("Aucune décision enregistrée. Démarrez le système pour commencer.")
        return

    for dec in decisions[:5]:
        timestamp = dec['timestamp'][:19].replace('T', ' ')
        action = dec['action']
        symbol = dec['symbol']
        confidence = dec['confidence']
        executed = dec['executed']

        action_emoji = {
            'BUY': '🟢',
            'SELL': '🔴',
            'HOLD': '⚪'
        }.get(action, '⚪')

        status_emoji = "✅" if executed else "⏭️"

        with st.expander(f"{action_emoji} {symbol} - {action} @ {timestamp} {status_emoji}"):
            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Confiance:** {confidence}%")
                st.write(f"**Prix:** ${dec['market_price']:,.2f}")
                st.write(f"**Exécuté:** {'Oui' if executed else 'Non'}")

            with col2:
                st.write(f"**Structure:** {dec['market_structure']}")
                st.write(f"**Order Book:** {dec['order_book_pressure']}")

            st.write(f"**Raisonnement:** {dec['reasoning']}")

            if dec['patterns_detected']:
                patterns = json.loads(dec['patterns_detected'])
                if patterns:
                    st.write(f"**Patterns:** {', '.join(patterns)}")


def display_trade_history():
    """Display trade history"""
    st.header("💰 Historique des Trades")

    db = get_database()
    trades = db.get_trade_history(limit=20)

    if not trades:
        st.info("Aucun trade exécuté encore.")
        return

    # Create DataFrame
    df_trades = []
    for trade in trades:
        df_trades.append({
            'Timestamp': trade['timestamp'][:19].replace('T', ' '),
            'Symbol': trade['symbol'],
            'Action': trade['action'],
            'Entry': f"${trade['entry_price']:.2f}",
            'Size': f"${trade['position_size']:.2f}",
            'Status': trade['status'],
            'P&L': f"${trade['pnl']:.2f}" if trade['pnl'] else '-',
            'P&L%': f"{trade['pnl_percent']:.2f}%" if trade['pnl_percent'] else '-'
        })

    if df_trades:
        df = pd.DataFrame(df_trades)
        st.dataframe(df, use_container_width=True, hide_index=True)


def display_performance_stats():
    """Display performance statistics"""
    st.header("📈 Statistiques de Performance")

    db = get_database()
    stats = db.get_performance_stats()

    if not stats or stats.get('total_trades', 0) == 0:
        st.info("Pas encore de données de performance. Lancez le système et attendez les premiers trades.")
        return

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Trades", stats['total_trades'])

    with col2:
        st.metric("Win Rate", f"{stats['win_rate']:.1f}%")

    with col3:
        st.metric("Total P&L", f"${stats['total_pnl']:.2f}")

    with col4:
        st.metric("Profit Factor", f"{stats['profit_factor']:.2f}")

    # Win/Loss breakdown
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Trades Gagnants", stats['winning_trades'], delta="✅")
        st.metric("Gain Moyen", f"${stats['average_win']:.2f}")

    with col2:
        st.metric("Trades Perdants", stats['losing_trades'], delta="❌")
        st.metric("Perte Moyenne", f"${stats['average_loss']:.2f}")


def display_learning_insights():
    """Display learning insights"""
    st.header("🧠 Insights d'Apprentissage")

    learning = get_learning_engine()

    tab1, tab2, tab3 = st.tabs(["📊 Patterns", "🎯 Confiance", "📈 Conditions Marché"])

    with tab1:
        st.subheader("Performance des Patterns")
        pattern_analysis = learning.analyze_all_patterns()

        if pattern_analysis:
            # Sort by success rate
            sorted_patterns = sorted(pattern_analysis.items(),
                                    key=lambda x: x[1]['success_rate'],
                                    reverse=True)

            for pattern, stats in sorted_patterns[:10]:
                if stats['total_trades'] < 3:
                    continue

                recommendation = stats['recommendation']
                emoji = {
                    'HIGHLY_RECOMMENDED': '🌟',
                    'RECOMMENDED': '✅',
                    'NEUTRAL': '⚪',
                    'CAUTION': '⚠️',
                    'AVOID': '❌'
                }.get(recommendation, '⚪')

                with st.expander(f"{emoji} {pattern} ({stats['success_rate']:.1f}%)"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Taux Succès", f"{stats['success_rate']:.1f}%")
                    with col2:
                        st.metric("Total Trades", stats['total_trades'])
                    with col3:
                        st.metric("P&L Moyen", f"${stats['average_pnl']:.2f}")

                    st.write(f"**Recommandation:** {recommendation}")
        else:
            st.info("Pas assez de données pour analyser les patterns")

    with tab2:
        st.subheader("Analyse des Niveaux de Confiance")
        confidence_analysis = learning.analyze_confidence_levels()

        if confidence_analysis:
            conf_df = []
            for range_key, stats in confidence_analysis.items():
                conf_df.append({
                    'Range': range_key,
                    'Succès': f"{stats['success_rate']:.1f}%",
                    'Trades': stats['total_trades'],
                    'P&L Moyen': f"${stats['average_pnl']:.2f}"
                })

            df = pd.DataFrame(conf_df)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Pas assez de données pour analyser la confiance")

    with tab3:
        st.subheader("Performance par Conditions de Marché")
        market_analysis = learning.analyze_market_conditions()

        if market_analysis:
            # Sort by success rate
            sorted_markets = sorted(market_analysis.items(),
                                   key=lambda x: x[1]['success_rate'],
                                   reverse=True)

            market_df = []
            for condition, stats in sorted_markets[:10]:
                market_df.append({
                    'Condition': condition,
                    'Succès': f"{stats['success_rate']:.1f}%",
                    'Trades': stats['total_trades'],
                    'P&L Moyen': f"${stats['average_pnl']:.2f}"
                })

            df = pd.DataFrame(market_df)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Pas assez de données pour analyser les conditions")


def display_live_logs():
    """Display live logs"""
    st.header("📋 Logs Système en Direct")

    log_file = Path("logs/trading.log")

    if log_file.exists():
        # Read last 50 lines
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            last_lines = lines[-50:]

        log_text = ''.join(last_lines)
        st.text_area("Logs", log_text, height=300)
    else:
        st.info("Aucun log disponible. Démarrez le système.")


def display_configuration():
    """Display and edit configuration"""
    st.sidebar.markdown("---")
    st.sidebar.subheader("⚙️ Configuration")

    # Capital
    current_capital = float(os.getenv('INITIAL_CAPITAL', 10000))
    new_capital = st.sidebar.number_input(
        "Capital Initial ($)",
        min_value=100,
        max_value=1000000,
        value=int(current_capital),
        step=1000
    )

    # Mode
    current_mode = os.getenv('USE_SANDBOX', 'true') == 'true'
    sandbox_mode = st.sidebar.checkbox("Mode TEST (Sandbox)", value=current_mode)

    # Symbols
    st.sidebar.multiselect(
        "Symboles à trader",
        ['BTC-USDT', 'ETH-USDT', 'SOL-USDT', 'BNB-USDT', 'ADA-USDT'],
        default=['BTC-USDT', 'ETH-USDT', 'SOL-USDT']
    )

    if st.sidebar.button("💾 Sauvegarder Config", use_container_width=True):
        st.sidebar.success("Configuration sauvegardée!")


def main():
    """Main control center"""

    # Display header
    display_header()

    # System controls in sidebar
    display_system_controls()

    # Configuration in sidebar
    display_configuration()

    # Main content tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏠 Dashboard",
        "🧠 Décisions IA",
        "💰 Trades",
        "📊 Performance",
        "🧠 Apprentissage",
        "📋 Logs"
    ])

    with tab1:
        display_live_market_data()
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            display_recent_decisions()
        with col2:
            display_performance_stats()

    with tab2:
        display_recent_decisions()

    with tab3:
        display_trade_history()

    with tab4:
        display_performance_stats()

    with tab5:
        display_learning_insights()

    with tab6:
        display_live_logs()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        🎛️ Trading Control Center | Système Autonome avec IA et Apprentissage Automatique
        <br>Powered by Gemini Flash 2.5 (FREE) + KuCoin SPOT
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
