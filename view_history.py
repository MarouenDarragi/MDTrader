"""
View Trading History - Simple CLI tool to view trading decisions and performance
"""

import sys
from pathlib import Path
from datetime import datetime
import json

sys.path.insert(0, str(Path(__file__).parent))

from core.trading_database import TradingDatabase
from core.learning_engine import LearningEngine


def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def view_recent_decisions(db, limit=10):
    """View recent trading decisions"""
    print_header(f"Recent {limit} Decisions")

    decisions = db.get_decision_history(limit=limit)

    if not decisions:
        print("No decisions found in database")
        return

    for dec in decisions:
        timestamp = dec['timestamp'][:19].replace('T', ' ')
        action = dec['action']
        symbol = dec['symbol']
        confidence = dec['confidence']
        executed = "✅ EXECUTED" if dec['executed'] else "⏭️  SKIPPED"

        action_emoji = {
            'BUY': '🟢',
            'SELL': '🔴',
            'HOLD': '⚪'
        }.get(action, '⚪')

        print(f"\n{action_emoji} [{timestamp}] {symbol} - {action}")
        print(f"   Confidence: {confidence}%")
        print(f"   Status: {executed}")
        print(f"   Reason: {dec['execution_reason']}")

        if action != 'HOLD':
            print(f"   Entry: ${dec['entry_price']:.2f} | Stop: ${dec['stop_loss']:.2f}")

        if dec['patterns_detected']:
            patterns = json.loads(dec['patterns_detected'])
            if patterns:
                print(f"   Patterns: {', '.join(patterns)}")


def view_trades(db, limit=10):
    """View executed trades"""
    print_header(f"Recent {limit} Trades")

    trades = db.get_trade_history(limit=limit)

    if not trades:
        print("No trades found in database")
        return

    for trade in trades:
        timestamp = trade['timestamp'][:19].replace('T', ' ')
        symbol = trade['symbol']
        action = trade['action']
        status = trade['status']

        action_emoji = '🟢' if action == 'BUY' else '🔴'
        status_emoji = '🔵' if status == 'OPEN' else ('✅' if trade.get('winning_trade') else '❌')

        print(f"\n{action_emoji} [{timestamp}] {symbol} - {action}")
        print(f"   Entry: ${trade['entry_price']:.2f} | Size: ${trade['position_size']:.2f}")
        print(f"   Stop Loss: ${trade['stop_loss']:.2f}")
        print(f"   Status: {status_emoji} {status}")

        if status == 'CLOSED':
            pnl = trade['pnl'] or 0
            pnl_pct = trade['pnl_percent'] or 0
            pnl_color = '🟢' if pnl > 0 else '🔴'
            print(f"   Exit: ${trade['exit_price']:.2f}")
            print(f"   P&L: {pnl_color} ${pnl:+.2f} ({pnl_pct:+.2f}%)")


def view_performance(db):
    """View overall performance statistics"""
    print_header("Performance Statistics")

    stats = db.get_performance_stats()

    if not stats or stats.get('total_trades', 0) == 0:
        print("No trading data available yet")
        return

    print(f"\n📊 Total Trades: {stats['total_trades']}")
    print(f"✅ Winning Trades: {stats['winning_trades']}")
    print(f"❌ Losing Trades: {stats['losing_trades']}")
    print(f"📈 Win Rate: {stats['win_rate']:.1f}%")
    print(f"\n💰 Total P&L: ${stats['total_pnl']:.2f}")
    print(f"📊 Average Win: ${stats['average_win']:.2f}")
    print(f"📉 Average Loss: ${stats['average_loss']:.2f}")
    print(f"⚡ Profit Factor: {stats['profit_factor']:.2f}")


def view_learning_insights(db):
    """View learning insights"""
    print_header("Learning Insights")

    insights = db.get_learning_insights()

    if not insights:
        print("No learning insights generated yet")
        print("Run the system for a while to generate insights")
        return

    for insight in insights[:10]:
        timestamp = insight['timestamp'][:19].replace('T', ' ')
        insight_type = insight['insight_type']

        print(f"\n[{timestamp}] {insight_type}")

        if insight_type == 'PATTERN_ANALYSIS' and insight['pattern']:
            print(f"   Pattern: {insight['pattern']}")
            print(f"   Success Rate: {insight['success_rate']:.1f}% ({insight['sample_size']} trades)")
            print(f"   Recommendation: {insight['recommendation']}")

        elif insight_type == 'CONFIDENCE_ANALYSIS':
            data = json.loads(insight['data']) if insight['data'] else {}
            print(f"   Best Range: {data.get('best_confidence_range', 'N/A')}")
            print(f"   {insight['recommendation']}")

        elif insight_type == 'MARKET_CONDITIONS':
            data = json.loads(insight['data']) if insight['data'] else {}
            print(f"   {insight['recommendation']}")


def view_pattern_analysis(db, learning):
    """View pattern performance analysis"""
    print_header("Pattern Performance Analysis")

    analysis = learning.analyze_all_patterns()

    if not analysis:
        print("Not enough data for pattern analysis yet")
        return

    # Sort by success rate
    sorted_patterns = sorted(analysis.items(), key=lambda x: x[1]['success_rate'], reverse=True)

    print(f"\nFound {len(sorted_patterns)} patterns\n")

    for pattern, stats in sorted_patterns:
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

        print(f"{emoji} {pattern}")
        print(f"   Success Rate: {stats['success_rate']:.1f}%")
        print(f"   Wins: {stats['wins']} | Losses: {stats['losses']} | Total: {stats['total_trades']}")
        print(f"   Avg P&L: ${stats['average_pnl']:.2f}")
        print(f"   Recommendation: {recommendation}\n")


def main():
    """Main menu"""
    db = TradingDatabase("data/trading.db")
    learning = LearningEngine(db)

    while True:
        print("\n" + "=" * 80)
        print("  📊 TRADING HISTORY VIEWER")
        print("=" * 80)
        print("\n1. View Recent Decisions")
        print("2. View Recent Trades")
        print("3. View Performance Statistics")
        print("4. View Learning Insights")
        print("5. Analyze Pattern Performance")
        print("6. Generate Learning Report")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()

        try:
            if choice == '1':
                limit = input("How many decisions to show? (default 10): ").strip() or '10'
                view_recent_decisions(db, int(limit))

            elif choice == '2':
                limit = input("How many trades to show? (default 10): ").strip() or '10'
                view_trades(db, int(limit))

            elif choice == '3':
                view_performance(db)

            elif choice == '4':
                view_learning_insights(db)

            elif choice == '5':
                view_pattern_analysis(db, learning)

            elif choice == '6':
                print_header("Generating Learning Report...")
                report = learning.generate_daily_report()

                if report.get('top_recommendations'):
                    print("\n--- TOP RECOMMENDATIONS ---")
                    for i, rec in enumerate(report['top_recommendations'], 1):
                        print(f"{i}. {rec}")

                print("\nReport generated successfully!")

            elif choice == '0':
                print("\nGoodbye!")
                break

            else:
                print("Invalid option, please try again")

        except Exception as e:
            print(f"\nError: {e}")

        input("\nPress Enter to continue...")

    db.close()


if __name__ == "__main__":
    main()
