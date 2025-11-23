"""
Trading Database - SQLite Database for storing all trading decisions and performance
Tracks every decision, trade execution, and performance metrics for learning
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class TradingDatabase:
    """
    Database for storing all trading activity:
    - Every AI decision (even HOLD decisions)
    - All executed trades
    - Performance metrics
    - Learning data for improving decisions
    """

    def __init__(self, db_path: str = "data/trading.db"):
        """Initialize database connection"""

        # Create data directory
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

        self._create_tables()
        logger.info(f"Trading database initialized: {db_path}")

    def _create_tables(self):
        """Create all required tables"""

        cursor = self.conn.cursor()

        # Table for ALL decisions (including HOLD)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                action TEXT NOT NULL,
                confidence REAL NOT NULL,
                reasoning TEXT,
                market_price REAL NOT NULL,
                market_structure TEXT,
                order_book_pressure TEXT,
                patterns_detected TEXT,
                entry_price REAL,
                stop_loss REAL,
                take_profit TEXT,
                position_size REAL,
                risk_reward REAL,
                executed BOOLEAN DEFAULT 0,
                execution_reason TEXT
            )
        """)

        # Table for executed trades
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id INTEGER,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                action TEXT NOT NULL,
                entry_price REAL NOT NULL,
                entry_time TEXT NOT NULL,
                position_size REAL NOT NULL,
                stop_loss REAL NOT NULL,
                take_profit TEXT,
                order_id TEXT,
                simulated BOOLEAN DEFAULT 1,
                status TEXT DEFAULT 'OPEN',
                exit_price REAL,
                exit_time TEXT,
                pnl REAL,
                pnl_percent REAL,
                winning_trade BOOLEAN,
                FOREIGN KEY (decision_id) REFERENCES decisions(id)
            )
        """)

        # Table for performance tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                total_capital REAL NOT NULL,
                total_trades INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                losing_trades INTEGER DEFAULT 0,
                win_rate REAL DEFAULT 0.0,
                total_pnl REAL DEFAULT 0.0,
                average_win REAL DEFAULT 0.0,
                average_loss REAL DEFAULT 0.0,
                profit_factor REAL DEFAULT 0.0,
                max_drawdown REAL DEFAULT 0.0,
                sharpe_ratio REAL DEFAULT 0.0
            )
        """)

        # Table for learning insights
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                insight_type TEXT NOT NULL,
                symbol TEXT,
                pattern TEXT,
                success_rate REAL,
                sample_size INTEGER,
                recommendation TEXT,
                data TEXT
            )
        """)

        self.conn.commit()
        logger.info("Database tables created/verified")

    def save_decision(self, symbol: str, decision: Dict, market_data: Dict, executed: bool = False, execution_reason: str = None) -> int:
        """
        Save an AI decision to database

        Args:
            symbol: Trading symbol
            decision: Full decision dict from Gemini
            market_data: Market data at decision time
            executed: Whether trade was executed
            execution_reason: Reason for execution/rejection

        Returns:
            Decision ID
        """
        try:
            cursor = self.conn.cursor()

            dec = decision['decision']
            analysis = decision['analysis']

            # Extract execution plan if exists
            entry_price = None
            stop_loss = None
            take_profit = None
            position_size = None
            risk_reward = None

            if dec['action'] != 'HOLD' and 'execution' in decision:
                exec_plan = decision['execution']
                risk_metrics = decision['risk_metrics']

                entry_price = exec_plan.get('entry_price')
                stop_loss = exec_plan.get('stop_loss')
                take_profit = json.dumps(exec_plan.get('take_profit', []))
                position_size = exec_plan.get('position_size_usdt')
                risk_reward = risk_metrics.get('risk_reward_ratio')

            cursor.execute("""
                INSERT INTO decisions (
                    timestamp, symbol, action, confidence, reasoning,
                    market_price, market_structure, order_book_pressure,
                    patterns_detected, entry_price, stop_loss, take_profit,
                    position_size, risk_reward, executed, execution_reason
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                symbol,
                dec['action'],
                dec['confidence'],
                dec['reasoning'],
                market_data['current_price'],
                analysis.get('market_structure'),
                analysis.get('order_book_pressure'),
                json.dumps(analysis.get('patterns_detected', [])),
                entry_price,
                stop_loss,
                take_profit,
                position_size,
                risk_reward,
                1 if executed else 0,
                execution_reason
            ))

            self.conn.commit()
            decision_id = cursor.lastrowid

            logger.info(f"Decision saved: ID={decision_id}, {symbol} {dec['action']} (Confidence: {dec['confidence']}%)")
            return decision_id

        except Exception as e:
            logger.error(f"Error saving decision: {e}")
            return None

    def save_trade(self, decision_id: int, symbol: str, action: str, trade_result: Dict, exec_plan: Dict) -> int:
        """
        Save an executed trade

        Returns:
            Trade ID
        """
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                INSERT INTO trades (
                    decision_id, timestamp, symbol, action,
                    entry_price, entry_time, position_size,
                    stop_loss, take_profit, order_id, simulated, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                decision_id,
                datetime.now().isoformat(),
                symbol,
                action,
                trade_result.get('filled_price', exec_plan['entry_price']),
                datetime.now().isoformat(),
                trade_result.get('filled_size', exec_plan['position_size_usdt']),
                exec_plan['stop_loss'],
                json.dumps(exec_plan['take_profit']),
                trade_result.get('order_id'),
                1 if trade_result.get('simulated', False) else 0,
                'OPEN'
            ))

            self.conn.commit()
            trade_id = cursor.lastrowid

            logger.info(f"Trade saved: ID={trade_id}, {symbol} {action} @ ${exec_plan['entry_price']:.2f}")
            return trade_id

        except Exception as e:
            logger.error(f"Error saving trade: {e}")
            return None

    def update_trade_exit(self, trade_id: int, exit_price: float, pnl: float, pnl_percent: float):
        """Update trade with exit information"""
        try:
            cursor = self.conn.cursor()

            winning = pnl > 0

            cursor.execute("""
                UPDATE trades
                SET exit_price = ?, exit_time = ?, pnl = ?, pnl_percent = ?,
                    winning_trade = ?, status = 'CLOSED'
                WHERE id = ?
            """, (
                exit_price,
                datetime.now().isoformat(),
                pnl,
                pnl_percent,
                1 if winning else 0,
                trade_id
            ))

            self.conn.commit()
            logger.info(f"Trade {trade_id} closed: P&L = ${pnl:.2f} ({pnl_percent:+.2f}%)")

        except Exception as e:
            logger.error(f"Error updating trade exit: {e}")

    def save_performance_snapshot(self, stats: Dict):
        """Save current performance metrics"""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                INSERT INTO performance (
                    timestamp, total_capital, total_trades, winning_trades,
                    losing_trades, win_rate, total_pnl, average_win,
                    average_loss, profit_factor, max_drawdown, sharpe_ratio
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                stats.get('capital', 0),
                stats.get('total_trades', 0),
                stats.get('winning_trades', 0),
                stats.get('losing_trades', 0),
                stats.get('win_rate', 0),
                stats.get('total_pnl', 0),
                stats.get('average_win', 0),
                stats.get('average_loss', 0),
                stats.get('profit_factor', 0),
                stats.get('max_drawdown', 0),
                stats.get('sharpe_ratio', 0)
            ))

            self.conn.commit()

        except Exception as e:
            logger.error(f"Error saving performance snapshot: {e}")

    def get_decision_history(self, symbol: str = None, limit: int = 100) -> List[Dict]:
        """Get decision history"""
        try:
            cursor = self.conn.cursor()

            if symbol:
                cursor.execute("""
                    SELECT * FROM decisions
                    WHERE symbol = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (symbol, limit))
            else:
                cursor.execute("""
                    SELECT * FROM decisions
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (limit,))

            return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Error getting decision history: {e}")
            return []

    def get_trade_history(self, symbol: str = None, status: str = None, limit: int = 100) -> List[Dict]:
        """Get trade history"""
        try:
            cursor = self.conn.cursor()

            query = "SELECT * FROM trades WHERE 1=1"
            params = []

            if symbol:
                query += " AND symbol = ?"
                params.append(symbol)

            if status:
                query += " AND status = ?"
                params.append(status)

            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)

            return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Error getting trade history: {e}")
            return []

    def get_performance_stats(self) -> Dict:
        """Get latest performance statistics"""
        try:
            cursor = self.conn.cursor()

            # Get total trades
            cursor.execute("SELECT COUNT(*) as total FROM trades")
            total_trades = cursor.fetchone()['total']

            # Get winning trades
            cursor.execute("SELECT COUNT(*) as winning FROM trades WHERE winning_trade = 1 AND status = 'CLOSED'")
            winning_trades = cursor.fetchone()['winning']

            # Get losing trades
            cursor.execute("SELECT COUNT(*) as losing FROM trades WHERE winning_trade = 0 AND status = 'CLOSED'")
            losing_trades = cursor.fetchone()['losing']

            # Get total P&L
            cursor.execute("SELECT SUM(pnl) as total_pnl FROM trades WHERE status = 'CLOSED'")
            total_pnl = cursor.fetchone()['total_pnl'] or 0

            # Get average win/loss
            cursor.execute("SELECT AVG(pnl) as avg_win FROM trades WHERE winning_trade = 1 AND status = 'CLOSED'")
            avg_win = cursor.fetchone()['avg_win'] or 0

            cursor.execute("SELECT AVG(pnl) as avg_loss FROM trades WHERE winning_trade = 0 AND status = 'CLOSED'")
            avg_loss = cursor.fetchone()['avg_loss'] or 0

            # Calculate metrics
            win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
            profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0

            return {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': win_rate,
                'total_pnl': total_pnl,
                'average_win': avg_win,
                'average_loss': avg_loss,
                'profit_factor': profit_factor
            }

        except Exception as e:
            logger.error(f"Error getting performance stats: {e}")
            return {}

    def analyze_pattern_performance(self, pattern: str) -> Dict:
        """Analyze performance of trades with a specific pattern"""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                SELECT t.*, d.patterns_detected
                FROM trades t
                JOIN decisions d ON t.decision_id = d.id
                WHERE d.patterns_detected LIKE ? AND t.status = 'CLOSED'
            """, (f'%{pattern}%',))

            trades = [dict(row) for row in cursor.fetchall()]

            if not trades:
                return {'success_rate': 0, 'sample_size': 0}

            winning = sum(1 for t in trades if t['winning_trade'])
            total = len(trades)

            return {
                'pattern': pattern,
                'success_rate': (winning / total * 100) if total > 0 else 0,
                'sample_size': total,
                'average_pnl': sum(t['pnl'] for t in trades) / total
            }

        except Exception as e:
            logger.error(f"Error analyzing pattern performance: {e}")
            return {}

    def get_learning_insights(self) -> List[Dict]:
        """Get stored learning insights"""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                SELECT * FROM learning_insights
                ORDER BY timestamp DESC
                LIMIT 50
            """)

            return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Error getting learning insights: {e}")
            return []

    def save_learning_insight(self, insight_type: str, data: Dict):
        """Save a learning insight"""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                INSERT INTO learning_insights (
                    timestamp, insight_type, symbol, pattern,
                    success_rate, sample_size, recommendation, data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                insight_type,
                data.get('symbol'),
                data.get('pattern'),
                data.get('success_rate'),
                data.get('sample_size'),
                data.get('recommendation'),
                json.dumps(data)
            ))

            self.conn.commit()

        except Exception as e:
            logger.error(f"Error saving learning insight: {e}")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


if __name__ == "__main__":
    # Test the database
    logging.basicConfig(level=logging.INFO)

    db = TradingDatabase("data/test_trading.db")

    # Test saving a decision
    test_decision = {
        'decision': {
            'action': 'BUY',
            'confidence': 85,
            'reasoning': 'Test decision'
        },
        'analysis': {
            'market_structure': 'UPTREND',
            'order_book_pressure': 'BULLISH',
            'patterns_detected': ['SUPPORT_BOUNCE', 'VOLUME_SPIKE']
        },
        'execution': {
            'entry_price': 50000,
            'stop_loss': 49000,
            'take_profit': [51000, 52000],
            'position_size_usdt': 100
        },
        'risk_metrics': {
            'risk_reward_ratio': 2.0
        }
    }

    test_market_data = {
        'current_price': 50000,
        'symbol': 'BTC-USDT'
    }

    decision_id = db.save_decision('BTC-USDT', test_decision, test_market_data, executed=True)
    print(f"Decision saved with ID: {decision_id}")

    # Get stats
    stats = db.get_performance_stats()
    print(f"Performance stats: {stats}")

    db.close()
