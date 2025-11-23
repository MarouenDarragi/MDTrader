"""
Execution Agent - Order execution and KuCoin API interface
"""

from kucoin.client import Client
from typing import Dict, Optional, List
import asyncio
import time
from datetime import datetime
import logging


class ExecutionAgent:
    """
    Agent responsible for executing trades and interacting with KuCoin API
    """

    def __init__(self, config: Dict):
        """
        Initialize execution agent

        Args:
            config: KuCoin API configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.active_orders = {}

        # Initialize KuCoin client
        try:
            self.client = Client(
                api_key=config.get('api_key'),
                api_secret=config.get('api_secret'),
                passphrase=config.get('api_passphrase')
            )

            # Expose client as separate attributes for backward compatibility
            self.trade_client = self.client
            self.user_client = self.client
            self.market_client = self.client

            self.logger.info("Execution agent initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize KuCoin client: {str(e)}")
            raise

    async def execute_trade(self, trade_decision: Dict) -> Dict:
        """
        Execute a trading decision

        Args:
            trade_decision: Trade decision from orchestrator

        Returns:
            Dict containing execution result
        """
        try:
            # Check if we should execute (not HOLD)
            action = trade_decision.get('action', 'HOLD')
            if action == 'HOLD':
                return {
                    'status': 'skipped',
                    'reason': 'Action is HOLD'
                }

            # Check balance
            if not await self.check_balance(trade_decision):
                return {
                    'status': 'failed',
                    'reason': 'Insufficient balance'
                }

            # Determine order type
            order_type = self.determine_order_type(trade_decision)

            # Place order
            if order_type == 'market':
                result = await self.place_market_order(trade_decision)
            else:
                result = await self.place_limit_order(trade_decision)

            # Setup stop loss and take profit if trade was filled
            if result.get('status') == 'filled':
                await self.setup_risk_orders(result, trade_decision)

            # Log trade
            self.log_trade(result)

            return result

        except Exception as e:
            self.logger.error(f"Execution error: {str(e)}")
            return {
                'status': 'failed',
                'reason': str(e)
            }

    async def check_balance(self, trade: Dict) -> bool:
        """
        Check if sufficient balance is available

        Args:
            trade: Trade details

        Returns:
            True if sufficient balance available
        """
        try:
            accounts = self.client.get_accounts()

            action = trade.get('action', 'BUY')
            symbol = trade.get('symbol', 'BTC-USDT')
            size = trade.get('size', 0)
            entry_price = trade.get('entry_price', 0)

            if action == 'BUY':
                # Need quote currency (USDT)
                required_currency = symbol.split('-')[1] if '-' in symbol else 'USDT'
                required_amount = size
            else:  # SELL
                # Need base currency
                required_currency = symbol.split('-')[0] if '-' in symbol else 'BTC'
                required_amount = size / entry_price if entry_price > 0 else 0

            # Find account for currency
            for account in accounts:
                if account['currency'] == required_currency and account['type'] == 'trade':
                    available = float(account['available'])
                    # Add 1% buffer for fees
                    return available >= required_amount * 1.01

            return False

        except Exception as e:
            self.logger.error(f"Error checking balance: {str(e)}")
            return False

    def determine_order_type(self, trade: Dict) -> str:
        """
        Determine optimal order type

        Args:
            trade: Trade details

        Returns:
            Order type ('market' or 'limit')
        """
        # Use market order for high confidence signals
        confidence = trade.get('confidence', 0)
        if confidence > 80:
            return 'market'

        # Use limit order for better price
        return 'limit'

    async def place_market_order(self, trade: Dict) -> Dict:
        """
        Place a market order

        Args:
            trade: Trade details

        Returns:
            Order result
        """
        try:
            symbol = trade.get('symbol', 'BTC-USDT')
            action = trade.get('action', 'BUY')
            size = trade.get('size', 0)
            entry_price = trade.get('entry_price', 0)

            side = 'buy' if action == 'BUY' else 'sell'

            # Calculate quantity
            if action == 'BUY':
                # For buy, size is in quote currency (USDT)
                # We need to specify funds (total USDT to spend)
                order_response = self.client.create_market_order(
                    symbol=symbol,
                    side=side,
                    funds=str(size)
                )
            else:
                # For sell, calculate quantity in base currency
                quantity = size / entry_price if entry_price > 0 else 0
                order_response = self.client.create_market_order(
                    symbol=symbol,
                    side=side,
                    size=str(quantity)
                )

            # Wait for order to fill
            order_id = order_response.get('orderId')
            order_details = await self.wait_for_order_fill(order_id)

            # Calculate actual fill price
            deal_size = float(order_details.get('dealSize', 0))
            deal_funds = float(order_details.get('dealFunds', 0))
            actual_price = deal_funds / deal_size if deal_size > 0 else entry_price

            return {
                'status': 'filled',
                'order_id': order_id,
                'symbol': symbol,
                'side': side,
                'size': deal_funds if action == 'BUY' else deal_size,
                'price': actual_price,
                'timestamp': datetime.now().isoformat(),
                'order_type': 'market'
            }

        except Exception as e:
            self.logger.error(f"Error placing market order: {str(e)}")
            return {
                'status': 'failed',
                'reason': str(e)
            }

    async def place_limit_order(self, trade: Dict) -> Dict:
        """
        Place a limit order

        Args:
            trade: Trade details

        Returns:
            Order result
        """
        try:
            symbol = trade.get('symbol', 'BTC-USDT')
            action = trade.get('action', 'BUY')
            size = trade.get('size', 0)
            entry_price = trade.get('entry_price', 0)

            side = 'buy' if action == 'BUY' else 'sell'

            # Adjust limit price slightly for faster fill
            if action == 'BUY':
                limit_price = entry_price * 1.0005  # +0.05%
                quantity = size / limit_price
            else:
                limit_price = entry_price * 0.9995  # -0.05%
                quantity = size / limit_price

            # Place limit order
            order_response = self.client.create_limit_order(
                symbol=symbol,
                side=side,
                price=str(limit_price),
                size=str(quantity)
            )

            # Wait for fill with timeout
            order_id = order_response.get('orderId')
            order_details = await self.wait_for_order_fill(order_id, timeout=30)

            # Check if filled
            if order_details.get('isActive'):
                # Cancel if not filled
                self.client.cancel_order(order_id)
                return {
                    'status': 'cancelled',
                    'reason': 'Order not filled within timeout'
                }

            return {
                'status': 'filled',
                'order_id': order_id,
                'symbol': symbol,
                'side': side,
                'size': float(order_details.get('dealFunds', size)),
                'price': float(order_details.get('price', limit_price)),
                'timestamp': datetime.now().isoformat(),
                'order_type': 'limit'
            }

        except Exception as e:
            self.logger.error(f"Error placing limit order: {str(e)}")
            return {
                'status': 'failed',
                'reason': str(e)
            }

    async def wait_for_order_fill(self, order_id: str, timeout: int = 60) -> Dict:
        """
        Wait for an order to fill

        Args:
            order_id: Order ID to monitor
            timeout: Timeout in seconds

        Returns:
            Order details
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                order = self.client.get_order(order_id)

                if not order.get('isActive'):  # Order filled
                    return order

                await asyncio.sleep(0.5)

            except Exception as e:
                self.logger.error(f"Error checking order status: {str(e)}")
                await asyncio.sleep(1)

        # Return last known state
        try:
            return self.client.get_order(order_id)
        except:
            return {'isActive': True}

    async def setup_risk_orders(self, filled_order: Dict, trade_decision: Dict):
        """
        Setup stop loss and take profit orders

        Args:
            filled_order: Filled order details
            trade_decision: Original trade decision
        """
        try:
            symbol = filled_order.get('symbol')
            side = filled_order.get('side')
            size = filled_order.get('size')
            entry_price = filled_order.get('price')

            # Determine exit side (opposite of entry)
            exit_side = 'sell' if side == 'buy' else 'buy'

            # Get stop loss and take profit levels
            stop_loss = trade_decision.get('stop_loss')
            take_profit = trade_decision.get('take_profit')

            # Store for monitoring
            order_id = filled_order.get('order_id')

            if stop_loss:
                self.active_orders[f"sl_{order_id}"] = {
                    'symbol': symbol,
                    'side': exit_side,
                    'size': size,
                    'stop_price': stop_loss,
                    'type': 'stop_loss',
                    'entry_price': entry_price
                }
                self.logger.info(f"Stop loss set at {stop_loss} for order {order_id}")

            if take_profit:
                self.active_orders[f"tp_{order_id}"] = {
                    'symbol': symbol,
                    'side': exit_side,
                    'size': size,
                    'limit_price': take_profit,
                    'type': 'take_profit',
                    'entry_price': entry_price
                }
                self.logger.info(f"Take profit set at {take_profit} for order {order_id}")

        except Exception as e:
            self.logger.error(f"Error setting up risk orders: {str(e)}")

    def log_trade(self, trade_result: Dict):
        """
        Log trade execution

        Args:
            trade_result: Trade result to log
        """
        self.logger.info(f"Trade executed: {trade_result}")

    async def get_open_orders(self) -> List[Dict]:
        """
        Get all open orders

        Returns:
            List of open orders
        """
        try:
            orders = self.client.get_orders(status='active')
            return orders.get('items', []) if isinstance(orders, dict) else []
        except Exception as e:
            self.logger.error(f"Error getting open orders: {str(e)}")
            return []

    async def cancel_all_orders(self, symbol: Optional[str] = None):
        """
        Cancel all open orders

        Args:
            symbol: Optional symbol to filter orders
        """
        try:
            if symbol:
                self.client.cancel_all_orders(symbol=symbol)
                self.logger.info(f"Cancelled all orders for {symbol}")
            else:
                orders = await self.get_open_orders()
                for order in orders:
                    try:
                        self.client.cancel_order(order.get('id'))
                    except Exception as e:
                        self.logger.error(f"Error cancelling order {order.get('id')}: {str(e)}")

                self.logger.info("Cancelled all open orders")

        except Exception as e:
            self.logger.error(f"Error cancelling orders: {str(e)}")

    async def get_account_balance(self, currency: str = 'USDT') -> float:
        """
        Get account balance for a specific currency

        Args:
            currency: Currency code

        Returns:
            Available balance
        """
        try:
            accounts = self.client.get_accounts()

            for account in accounts:
                if account.get('currency') == currency and account.get('type') == 'trade':
                    return float(account.get('available', 0))

            return 0.0

        except Exception as e:
            self.logger.error(f"Error getting balance: {str(e)}")
            return 0.0

    async def get_current_price(self, symbol: str) -> float:
        """
        Get current market price for a symbol

        Args:
            symbol: Trading pair symbol

        Returns:
            Current price
        """
        try:
            ticker = self.client.get_ticker(symbol)
            return float(ticker.get('price', 0))
        except Exception as e:
            self.logger.error(f"Error getting price: {str(e)}")
            return 0.0
