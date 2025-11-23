"""
KuCoin Multi-Agent Trading System
Main orchestration module
"""

import asyncio
import yaml
import os
import signal
import sys
from datetime import datetime
from typing import Dict
from pathlib import Path

from dotenv import load_dotenv

from agents import (
    OrchestratorAgent,
    MarketAnalysisAgent,
    RiskManagementAgent,
    ExecutionAgent
)
from monitoring.dashboard import TradingDashboard
from utils.database import DatabaseManager
from utils.logger import setup_logger, TradingLogger


class KuCoinTradingSystem:
    """
    Main trading system orchestrator
    """

    def __init__(self, config_path: str = 'config/config.yaml'):
        """
        Initialize the trading system

        Args:
            config_path: Path to configuration file
        """
        # Load environment variables
        load_dotenv()

        # Load configuration
        self.config = self.load_config(config_path)

        # Setup logging
        log_config = self.config.get('logging', {})
        self.logger = setup_logger(
            'trading_system',
            log_file=log_config.get('file', 'logs/trading_system.log'),
            level=log_config.get('level', 'INFO')
        )

        self.trading_logger = TradingLogger()

        # System state
        self.running = False
        self.agents = {}
        self.db = None
        self.dashboard = None

        self.logger.info("=" * 60)
        self.logger.info("KuCoin Multi-Agent Trading System Initializing...")
        self.logger.info("=" * 60)

        # Initialize system
        self.initialize_system()

    def load_config(self, path: str) -> Dict:
        """
        Load configuration from YAML file

        Args:
            path: Path to config file

        Returns:
            Configuration dictionary
        """
        try:
            # Expand environment variables in config
            with open(path, 'r') as f:
                config_str = f.read()

            # Replace environment variables
            for key, value in os.environ.items():
                config_str = config_str.replace(f'${{{key}}}', value)

            config = yaml.safe_load(config_str)

            # Validate required configuration
            self.validate_config(config)

            return config

        except FileNotFoundError:
            print(f"Configuration file not found: {path}")
            print("Please create a config file based on config/config.yaml")
            sys.exit(1)
        except Exception as e:
            print(f"Error loading configuration: {str(e)}")
            sys.exit(1)

    def validate_config(self, config: Dict):
        """Validate configuration has required fields"""
        required_keys = ['kucoin', 'trading', 'risk']

        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing required configuration section: {key}")

        # Check KuCoin credentials
        kucoin_config = config['kucoin']
        if not all([
            kucoin_config.get('api_key'),
            kucoin_config.get('api_secret'),
            kucoin_config.get('api_passphrase')
        ]):
            raise ValueError("KuCoin API credentials not configured. Check .env file.")

    def initialize_system(self):
        """Initialize all system components"""
        try:
            self.logger.info("Initializing system components...")

            # Initialize database
            db_config = self.config.get('database', {})
            self.db = DatabaseManager(db_config)
            self.logger.info("✓ Database manager initialized")

            # Initialize agents
            self.logger.info("Initializing trading agents...")

            # Market analysis agent
            self.agents['market_analysis'] = MarketAnalysisAgent(self.config)
            self.logger.info("✓ Market Analysis Agent initialized")

            # Risk management agent
            self.agents['risk_management'] = RiskManagementAgent(self.config)
            self.logger.info("✓ Risk Management Agent initialized")

            # Execution agent
            self.agents['execution'] = ExecutionAgent(self.config['kucoin'])
            self.logger.info("✓ Execution Agent initialized")

            # Orchestrator agent (coordinates all others)
            self.agents['orchestrator'] = OrchestratorAgent(self.config)

            # Register agents with orchestrator
            self.agents['orchestrator'].register_agent('market_analysis', self.agents['market_analysis'])
            self.agents['orchestrator'].register_agent('risk_management', self.agents['risk_management'])
            self.agents['orchestrator'].register_agent('execution', self.agents['execution'])

            self.logger.info("✓ Orchestrator Agent initialized and agents registered")

            # Initialize dashboard
            self.dashboard = TradingDashboard(self.config)
            self.logger.info("✓ Monitoring Dashboard initialized")

            # Get initial balance
            initial_balance = asyncio.run(
                self.agents['execution'].get_account_balance('USDT')
            )
            self.agents['risk_management'].set_portfolio_value(initial_balance)
            self.logger.info(f"✓ Initial balance: {initial_balance} USDT")

            self.logger.info("=" * 60)
            self.logger.info("System initialization complete!")
            self.logger.info("=" * 60)

        except Exception as e:
            self.logger.error(f"Failed to initialize system: {str(e)}")
            raise

    async def start(self):
        """Start the trading system"""
        self.running = True
        self.logger.info("Starting trading system...")

        # Display system info
        self.display_system_info()

        # Create async tasks
        tasks = [
            self.trading_loop(),
            self.monitoring_loop(),
            self.risk_monitoring_loop()
        ]

        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received")
            await self.shutdown()
        except Exception as e:
            self.logger.error(f"Fatal error in main loop: {str(e)}")
            await self.shutdown()

    def display_system_info(self):
        """Display system information"""
        trading_config = self.config.get('trading', {})

        self.logger.info("\n" + "=" * 60)
        self.logger.info("TRADING SYSTEM CONFIGURATION")
        self.logger.info("=" * 60)
        self.logger.info(f"Symbols: {', '.join(trading_config.get('symbols', []))}")
        self.logger.info(f"Timeframe: {trading_config.get('timeframe', '15min')}")
        self.logger.info(f"Trading Interval: {trading_config.get('interval', 60)}s")
        self.logger.info(f"Mode: {'SANDBOX' if self.config['kucoin'].get('sandbox') else 'LIVE'}")
        self.logger.info("=" * 60 + "\n")

    async def trading_loop(self):
        """Main trading loop"""
        symbols = self.config['trading']['symbols']
        interval = self.config['trading']['interval']

        self.logger.info(f"Trading loop started - monitoring {len(symbols)} symbols")

        while self.running:
            try:
                for symbol in symbols:
                    self.logger.debug(f"Analyzing {symbol}...")

                    # Prepare market data
                    market_data = {
                        'symbol': symbol,
                        'timeframe': self.config['trading']['timeframe']
                    }

                    # Get trading decision from orchestrator
                    decision = await self.agents['orchestrator'].coordinate_trading_decision(
                        market_data
                    )

                    # Log decision
                    self.trading_logger.signal(
                        symbol=symbol,
                        signal_type=decision.get('action', 'HOLD'),
                        confidence=decision.get('confidence', 0),
                        reasoning=decision.get('reasoning', '')
                    )

                    # Execute if not HOLD
                    if decision['action'] != 'HOLD':
                        # Assess risk
                        risk_assessment = await self.agents['risk_management'].assess(decision)

                        if risk_assessment['approved']:
                            # Merge decision with risk parameters
                            trade_params = {**decision, **risk_assessment}

                            # Execute trade
                            result = await self.agents['execution'].execute_trade(trade_params)

                            if result['status'] == 'filled':
                                # Update risk management
                                self.agents['risk_management'].update_portfolio_state(result)

                                # Save to database
                                await self.db.insert_trade(result)

                                # Log success
                                self.trading_logger.trade(
                                    action=result['side'].upper(),
                                    symbol=result['symbol'],
                                    price=result['price'],
                                    size=result['size'],
                                    order_id=result.get('order_id')
                                )

                                self.logger.info(f"✓ Trade executed successfully: {result['order_id']}")
                            else:
                                self.logger.warning(f"Trade execution failed: {result.get('reason')}")
                        else:
                            self.logger.info(
                                f"Trade rejected by risk management: "
                                f"{', '.join(risk_assessment['reasons'])}"
                            )

                # Wait before next cycle
                await asyncio.sleep(interval)

            except Exception as e:
                self.logger.error(f"Error in trading loop: {str(e)}", exc_info=True)
                await asyncio.sleep(60)  # Wait 1 minute on error

    async def monitoring_loop(self):
        """Performance monitoring loop"""
        update_interval = self.config.get('monitoring', {}).get('update_interval', 5)

        self.logger.info("Monitoring loop started")

        while self.running:
            try:
                # Collect metrics
                metrics = {
                    'portfolio': self.agents['risk_management'].get_risk_metrics(),
                    'open_orders': await self.agents['execution'].get_open_orders(),
                    'timestamp': datetime.now()
                }

                # Update dashboard
                await self.dashboard.update(metrics)

                # Save metrics to database
                await self.db.insert_metrics(metrics)

                # Log performance periodically
                portfolio = metrics['portfolio']
                if portfolio:
                    self.trading_logger.performance(portfolio)

                await asyncio.sleep(update_interval)

            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
                await asyncio.sleep(10)

    async def risk_monitoring_loop(self):
        """Risk monitoring loop"""
        self.logger.info("Risk monitoring loop started")

        while self.running:
            try:
                risk_metrics = self.agents['risk_management'].get_risk_metrics()

                # Check for risk alerts
                daily_pnl_pct = risk_metrics.get('daily_pnl_percentage', 0)

                if daily_pnl_pct < -1.5:
                    self.trading_logger.risk_alert(
                        f"Daily loss approaching limit: {daily_pnl_pct:.2f}%",
                        level='warning'
                    )

                if daily_pnl_pct < -2:
                    self.trading_logger.risk_alert(
                        f"Daily loss limit reached: {daily_pnl_pct:.2f}% - Halting trading",
                        level='error'
                    )
                    # Could implement emergency stop here

                # Check drawdown
                drawdown = risk_metrics.get('drawdown', 0)
                if drawdown > 4:
                    self.trading_logger.risk_alert(
                        f"Drawdown warning: {drawdown:.2f}%",
                        level='warning'
                    )

                await asyncio.sleep(30)  # Check every 30 seconds

            except Exception as e:
                self.logger.error(f"Error in risk monitoring: {str(e)}")
                await asyncio.sleep(60)

    async def shutdown(self):
        """Gracefully shutdown the system"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("Shutting down trading system...")
        self.logger.info("=" * 60)

        self.running = False

        try:
            # Cancel all open orders
            self.logger.info("Cancelling all open orders...")
            await self.agents['execution'].cancel_all_orders()

            # Save final state
            final_state = {
                'portfolio': self.agents['risk_management'].get_risk_metrics(),
                'timestamp': datetime.now()
            }

            await self.db.save_final_state(final_state)
            self.logger.info("✓ Final state saved")

            # Close database
            await self.db.close()
            self.logger.info("✓ Database closed")

            # Stop dashboard
            self.dashboard.stop()

            self.logger.info("=" * 60)
            self.logger.info("Shutdown complete. Goodbye!")
            self.logger.info("=" * 60)

        except Exception as e:
            self.logger.error(f"Error during shutdown: {str(e)}")


def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print("\n\nShutdown signal received. Stopping system safely...")
    sys.exit(0)


def main():
    """Main entry point"""
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print("\n")
    print("=" * 60)
    print("  KuCoin Multi-Agent Trading System")
    print("  Version 1.0.0")
    print("=" * 60)
    print("\n")

    # Check for config file
    config_file = 'config/config.yaml'
    if not Path(config_file).exists():
        print(f"❌ Configuration file not found: {config_file}")
        print("Please create a configuration file based on the example.")
        sys.exit(1)

    # Check for .env file
    if not Path('.env').exists():
        print("⚠️  Warning: .env file not found")
        print("Please create a .env file with your API credentials")
        print("See .env.example for reference")
        sys.exit(1)

    try:
        # Create and start system
        system = KuCoinTradingSystem(config_file)

        # Run system
        asyncio.run(system.start())

    except KeyboardInterrupt:
        print("\n\nSystem stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
