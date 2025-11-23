"""
Main Trading System - Combines KuCoin Spot + Gemini Brain
Simple, autonomous trading system for SPOT markets only
"""

import os
import yaml
import logging
import asyncio
import time
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from core.kucoin_spot import KuCoinSpotClient
from core.gemini_brain import GeminiTradingBrain
from core.trading_database import TradingDatabase
from core.learning_engine import LearningEngine

logger = logging.getLogger(__name__)


class SimpleTradingSystem:
    """
    Autonomous trading system with learning capabilities:
    - Fetches real market data from KuCoin SPOT
    - Analyzes with Gemini Flash 2.5
    - Executes trades based on AI decisions
    - LEARNS from past decisions to improve
    - Stores complete history in database
    """

    def __init__(self, config_path: str = 'config/simple_config.yaml'):
        """Initialize the trading system"""

        # Load configuration
        self.config = self._load_config(config_path)

        # Initialize KuCoin client
        self.kucoin = KuCoinSpotClient(
            is_sandbox=self.config['trading'].get('use_sandbox', True)
        )

        # Initialize Gemini brain
        self.gemini = GeminiTradingBrain(
            model=self.config['gemini']['model']
        )

        # Initialize DATABASE for complete history
        self.db = TradingDatabase("data/trading.db")
        logger.info("✅ Database initialized - All decisions will be saved")

        # Initialize LEARNING ENGINE
        self.learning = LearningEngine(self.db)
        logger.info("✅ Learning Engine initialized - System will learn from past trades")

        # Trading state
        self.capital = float(os.getenv('INITIAL_CAPITAL', 10000))
        self.initial_capital = self.capital
        self.open_positions = {}  # Changed to dict for tracking by ID
        self.trade_history = []

        # Statistics (will be loaded from DB)
        self.stats = self.db.get_performance_stats()

        # Control flags
        self.running = False
        self.last_analysis_time = {}
        self.last_learning_update = time.time()

        logger.info(f"Trading System initialized (Capital: ${self.capital:,.2f})")
        logger.info(f"Historical Performance: {self.stats.get('total_trades', 0)} trades, {self.stats.get('win_rate', 0):.1f}% win rate")

    def _load_config(self, config_path: str) -> Dict:
        """Load YAML configuration"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise

    async def start(self):
        """Start the trading system"""
        self.running = True
        logger.info("=" * 60)
        logger.info("TRADING SYSTEM STARTING")
        logger.info(f"Mode: {'SANDBOX' if self.config['trading']['use_sandbox'] else 'LIVE'}")
        logger.info(f"Capital: ${self.capital:,.2f}")
        logger.info(f"Symbols: {', '.join(self.config['trading']['symbols'])}")
        logger.info(f"Analysis Interval: {self.config['trading']['analysis_interval']}s")
        logger.info("=" * 60)

        # Main trading loop
        while self.running:
            try:
                await self.trading_cycle()

                # Wait before next cycle
                await asyncio.sleep(self.config['trading']['analysis_interval'])

            except KeyboardInterrupt:
                logger.info("Shutdown signal received...")
                break
            except Exception as e:
                logger.error(f"Error in trading cycle: {e}")
                await asyncio.sleep(60)  # Wait 1 minute on error

        await self.shutdown()

    async def trading_cycle(self):
        """Execute one trading cycle for all symbols"""

        for symbol in self.config['trading']['symbols']:
            try:
                # Check if enough time has passed since last analysis
                if not self._should_analyze(symbol):
                    continue

                logger.info(f"\n{'='*50}")
                logger.info(f"Analyzing {symbol}...")
                logger.info(f"{'='*50}")

                # 1. Fetch market data from KuCoin
                market_data = self.kucoin.get_market_data(
                    symbol,
                    lookback_candles=self.config['pattern_discovery']['lookback_candles']
                )

                if not market_data or not market_data.get('current_price'):
                    logger.warning(f"No market data for {symbol}, skipping...")
                    continue

                # Log current market state
                self._log_market_state(market_data)

                # 2. Get AI analysis and decision from Gemini
                decision = self.gemini.analyze_and_decide(
                    market_data,
                    capital=self.capital,
                    open_positions=len(self.open_positions)
                )

                if not decision or not decision.get('decision'):
                    logger.warning(f"No decision from Gemini for {symbol}")
                    continue

                # 3. Apply LEARNING - Get recommendations based on past performance
                learning_recommendations = self.learning.get_trade_recommendations(decision)

                logger.info(f"\n--- 🧠 LEARNING ENGINE FEEDBACK ---")
                logger.info(f"Original Confidence: {learning_recommendations['original_confidence']}%")
                logger.info(f"Adjusted Confidence: {learning_recommendations['adjusted_confidence']}%")

                if learning_recommendations['adjustments']:
                    logger.info("Positive Adjustments:")
                    for adj in learning_recommendations['adjustments']:
                        logger.info(f"  ✅ {adj}")

                if learning_recommendations['warnings']:
                    logger.info("Warnings:")
                    for warn in learning_recommendations['warnings']:
                        logger.info(f"  ⚠️  {warn}")

                # Update decision confidence with learned adjustments
                original_confidence = decision['decision']['confidence']
                decision['decision']['confidence'] = learning_recommendations['adjusted_confidence']

                # 4. Log the decision
                self._log_decision(decision)

                # 5. Save decision to DATABASE (every decision, even HOLD)
                executed = False
                execution_reason = None

                if decision['decision']['action'] != 'HOLD' and learning_recommendations['should_trade']:
                    execution_reason = "Passed all checks"
                elif decision['decision']['action'] != 'HOLD' and not learning_recommendations['should_trade']:
                    execution_reason = "Rejected by learning engine"
                else:
                    execution_reason = "HOLD decision"

                decision_id = self.db.save_decision(
                    symbol,
                    decision,
                    market_data,
                    executed=executed,
                    execution_reason=execution_reason
                )

                # 6. Execute trade if conditions are met
                if decision['decision']['action'] != 'HOLD' and learning_recommendations['should_trade']:
                    await self._execute_trade(symbol, decision, market_data, decision_id)
                elif decision['decision']['action'] != 'HOLD':
                    logger.info(f"Trade REJECTED by learning engine (adjusted confidence: {learning_recommendations['adjusted_confidence']}%)")

                # Update last analysis time
                self.last_analysis_time[symbol] = time.time()

                # Periodic learning update
                await self._periodic_learning_update()

            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
                continue

    def _should_analyze(self, symbol: str) -> bool:
        """Check if enough time has passed since last analysis"""
        if symbol not in self.last_analysis_time:
            return True

        elapsed = time.time() - self.last_analysis_time[symbol]
        interval = self.config['trading']['analysis_interval']

        return elapsed >= interval

    def _log_market_state(self, market_data: Dict):
        """Log current market state"""
        logger.info(f"Price: ${market_data['current_price']:,.2f}")
        logger.info(f"24h Change: {market_data['change_24h']*100:+.2f}%")
        logger.info(f"24h Volume: ${market_data['volume_24h']:,.0f}")
        logger.info(f"Spread: {market_data['spread']:.4f}%")

    def _log_decision(self, decision: Dict):
        """Log AI decision"""
        dec = decision['decision']
        analysis = decision['analysis']

        logger.info(f"\n--- GEMINI ANALYSIS ---")
        logger.info(f"Market Structure: {analysis['market_structure']}")
        logger.info(f"Order Book Pressure: {analysis['order_book_pressure']}")
        logger.info(f"Patterns: {', '.join(analysis['patterns_detected']) if analysis['patterns_detected'] else 'None'}")

        logger.info(f"\n--- DECISION ---")
        logger.info(f"Action: {dec['action']}")
        logger.info(f"Confidence: {dec['confidence']}%")
        logger.info(f"Reasoning: {dec['reasoning']}")

        if dec['action'] != 'HOLD':
            exec_info = decision['execution']
            risk = decision['risk_metrics']

            logger.info(f"\n--- EXECUTION PLAN ---")
            logger.info(f"Entry: ${exec_info['entry_price']:,.2f}")
            logger.info(f"Size: ${exec_info['position_size_usdt']:,.2f}")
            logger.info(f"Stop Loss: ${exec_info['stop_loss']:,.2f}")
            logger.info(f"Take Profit: {exec_info['take_profit']}")
            logger.info(f"Risk/Reward: {risk['risk_reward_ratio']:.2f}")
            logger.info(f"Max Loss: ${risk['max_loss_usdt']:,.2f}")

    async def _periodic_learning_update(self):
        """Perform periodic learning analysis"""
        # Update every hour
        if time.time() - self.last_learning_update > 3600:
            logger.info("\n" + "="*60)
            logger.info("🧠 PERFORMING LEARNING ANALYSIS...")
            logger.info("="*60)

            try:
                report = self.learning.generate_daily_report()

                if report.get('top_recommendations'):
                    logger.info("\n--- TOP RECOMMENDATIONS ---")
                    for i, rec in enumerate(report['top_recommendations'], 1):
                        logger.info(f"{i}. {rec}")

                self.last_learning_update = time.time()

            except Exception as e:
                logger.error(f"Error in learning update: {e}")

    async def _execute_trade(self, symbol: str, decision: Dict, market_data: Dict, decision_id: int = None):
        """Execute trade based on AI decision"""

        dec = decision['decision']
        exec_plan = decision['execution']
        risk_metrics = decision['risk_metrics']

        # Check confidence threshold
        if dec['confidence'] < self.config['risk']['min_confidence']:
            logger.info(f"Confidence {dec['confidence']}% below threshold {self.config['risk']['min_confidence']}%, skipping trade")
            return

        # Check if we have too many open positions
        if len(self.open_positions) >= self.config['risk']['max_open_positions']:
            logger.info(f"Maximum positions ({self.config['risk']['max_open_positions']}) reached, skipping trade")
            return

        # Check position size limits
        position_size = exec_plan['position_size_usdt']
        max_position = self.capital * self.config['risk']['max_position_size']

        if position_size > max_position:
            logger.warning(f"Position size ${position_size:,.2f} exceeds max ${max_position:,.2f}, adjusting...")
            position_size = max_position
            exec_plan['position_size_usdt'] = position_size

        # Check minimum order size
        if position_size < self.config['trading']['min_order_size']:
            logger.info(f"Position size ${position_size:,.2f} below minimum, skipping trade")
            return

        # Check risk/reward ratio
        if risk_metrics['risk_reward_ratio'] < self.config['risk']['risk_reward_ratio']:
            logger.info(f"Risk/Reward {risk_metrics['risk_reward_ratio']:.2f} below minimum {self.config['risk']['risk_reward_ratio']}, skipping trade")
            return

        logger.info(f"\n{'!'*50}")
        logger.info(f"EXECUTING TRADE: {dec['action']} {symbol}")
        logger.info(f"Size: ${position_size:,.2f}")
        logger.info(f"Confidence: {dec['confidence']}%")
        logger.info(f"{'!'*50}")

        # Execute the trade (or simulate in sandbox mode)
        if self.config['trading']['use_sandbox']:
            # Simulate trade
            trade_result = self._simulate_trade(symbol, dec['action'], position_size, exec_plan)
        else:
            # Real trade execution
            trade_result = self._place_real_trade(symbol, dec['action'], position_size, exec_plan)

        # Record trade in memory AND database
        if trade_result['success']:
            trade_id = self._record_trade(symbol, decision, trade_result, market_data, decision_id)

            # Update decision as executed in database
            if decision_id:
                # Decision was executed, update in DB
                pass  # Already marked as executed

            # Save to open positions for tracking
            self.open_positions[trade_id] = {
                'symbol': symbol,
                'trade_id': trade_id,
                'decision_id': decision_id,
                'entry_price': trade_result.get('filled_price', exec_plan['entry_price']),
                'size': trade_result.get('filled_size', position_size),
                'stop_loss': exec_plan['stop_loss'],
                'take_profit': exec_plan['take_profit'],
                'timestamp': datetime.now()
            }

    def _simulate_trade(self, symbol: str, action: str, size: float, exec_plan: Dict) -> Dict:
        """Simulate a trade (for testing/sandbox mode)"""
        logger.info("[SIMULATED] Trade would be executed here")

        return {
            'success': True,
            'simulated': True,
            'order_id': f"SIM_{int(time.time())}",
            'filled_price': exec_plan['entry_price'],
            'filled_size': size,
            'timestamp': datetime.now().isoformat()
        }

    def _place_real_trade(self, symbol: str, action: str, size: float, exec_plan: Dict) -> Dict:
        """Place real trade on KuCoin"""
        try:
            if exec_plan['strategy'] == 'market':
                # Market order
                result = self.kucoin.place_market_order(
                    symbol=symbol,
                    side=action.lower(),
                    size=size
                )
            else:
                # Limit order
                result = self.kucoin.place_limit_order(
                    symbol=symbol,
                    side=action.lower(),
                    price=exec_plan['entry_price'],
                    size=size / exec_plan['entry_price'] if action == 'BUY' else size
                )

            return result

        except Exception as e:
            logger.error(f"Error placing real trade: {e}")
            return {'success': False, 'message': str(e)}

    def _record_trade(self, symbol: str, decision: Dict, trade_result: Dict, market_data: Dict, decision_id: int = None):
        """Record executed trade in memory and database"""

        trade_record = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'action': decision['decision']['action'],
            'confidence': decision['decision']['confidence'],
            'reasoning': decision['decision']['reasoning'],
            'entry_price': trade_result.get('filled_price', decision['execution']['entry_price']),
            'size': trade_result.get('filled_size', decision['execution']['position_size_usdt']),
            'stop_loss': decision['execution']['stop_loss'],
            'take_profit': decision['execution']['take_profit'],
            'risk_reward': decision['risk_metrics']['risk_reward_ratio'],
            'simulated': trade_result.get('simulated', False),
            'order_id': trade_result.get('order_id', 'N/A')
        }

        self.trade_history.append(trade_record)
        self.stats['total_trades'] += 1

        # Save to database
        trade_id = self.db.save_trade(
            decision_id,
            symbol,
            decision['decision']['action'],
            trade_result,
            decision['execution']
        )

        logger.info(f"\n>>> Trade recorded: {trade_record['order_id']} (DB ID: {trade_id})")

        return trade_id

    def get_stats(self) -> Dict:
        """Get current statistics"""
        return {
            'capital': self.capital,
            'open_positions': len(self.open_positions),
            'total_trades': self.stats['total_trades'],
            'profitable_trades': self.stats['profitable_trades'],
            'win_rate': self.stats['win_rate'],
            'total_pnl': self.stats['total_pnl']
        }

    async def shutdown(self):
        """Gracefully shutdown the system"""
        self.running = False

        logger.info("\n" + "=" * 60)
        logger.info("SHUTTING DOWN TRADING SYSTEM")
        logger.info("=" * 60)

        # Generate final learning report
        logger.info("\n🧠 Generating final learning report...")
        final_report = self.learning.generate_daily_report()

        # Display final statistics
        stats = self.db.get_performance_stats()
        logger.info(f"\n--- FINAL STATISTICS ---")
        logger.info(f"Initial Capital: ${self.initial_capital:,.2f}")
        logger.info(f"Final Capital: ${self.capital:,.2f}")
        logger.info(f"Total P&L: ${self.capital - self.initial_capital:,.2f}")
        logger.info(f"Total Trades: {stats.get('total_trades', 0)}")
        logger.info(f"Winning Trades: {stats.get('winning_trades', 0)}")
        logger.info(f"Losing Trades: {stats.get('losing_trades', 0)}")
        logger.info(f"Win Rate: {stats.get('win_rate', 0):.1f}%")
        logger.info(f"Average Win: ${stats.get('average_win', 0):.2f}")
        logger.info(f"Average Loss: ${stats.get('average_loss', 0):.2f}")
        logger.info(f"Profit Factor: {stats.get('profit_factor', 0):.2f}")

        if final_report.get('top_recommendations'):
            logger.info(f"\n--- LEARNING INSIGHTS ---")
            for i, rec in enumerate(final_report['top_recommendations'], 1):
                logger.info(f"{i}. {rec}")

        # Save final performance snapshot
        self.db.save_performance_snapshot({
            'capital': self.capital,
            **stats
        })

        # Close database connection
        self.db.close()

        logger.info("\nSystem shutdown complete")


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/simple_trading.log')
        ]
    )

    # Create logs directory if it doesn't exist
    Path('logs').mkdir(exist_ok=True)

    # Start the system
    system = SimpleTradingSystem()

    try:
        asyncio.run(system.start())
    except KeyboardInterrupt:
        print("\nSystem stopped by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        logger.exception("Fatal error")
