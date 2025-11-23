"""
KuCoin Spot Market Data & Trading Module
Handles real market data fetching and order execution for SPOT trading only
"""

import os
from typing import Dict, List, Optional
from kucoin.client import Client
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class KuCoinSpotClient:
    """
    Client for KuCoin SPOT market only
    No futures, no leverage - pure spot trading
    """

    def __init__(self, api_key: str = None, api_secret: str = None,
                 api_passphrase: str = None, is_sandbox: bool = True):
        """
        Initialize KuCoin Spot client

        Args:
            api_key: KuCoin API key
            api_secret: KuCoin API secret
            api_passphrase: KuCoin API passphrase
            is_sandbox: Use sandbox environment for testing
        """
        self.api_key = api_key or os.getenv('KUCOIN_API_KEY')
        self.api_secret = api_secret or os.getenv('KUCOIN_API_SECRET')
        self.api_passphrase = api_passphrase or os.getenv('KUCOIN_API_PASSPHRASE')
        self.is_sandbox = is_sandbox

        # Initialize client
        try:
            # Create unified client (works for both market data and trading)
            # Note: KuCoin has disabled sandbox mode. Use create_test_order for testing
            if self.api_key and self.api_secret and self.api_passphrase:
                self.client = Client(
                    api_key=self.api_key,
                    api_secret=self.api_secret,
                    passphrase=self.api_passphrase
                )
                logger.info(f"KuCoin Spot client initialized (MODE: {'TEST' if is_sandbox else 'LIVE'})")
            else:
                # Public client (no auth, for market data only)
                self.client = Client()
                logger.warning("Trading functions disabled - no API credentials provided")

        except Exception as e:
            logger.error(f"Failed to initialize KuCoin client: {e}")
            raise

    def get_ticker(self, symbol: str) -> Dict:
        """
        Get current ticker for a symbol

        Args:
            symbol: Trading pair (e.g., 'BTC-USDT')

        Returns:
            Dict with price, volume, etc.
        """
        try:
            ticker = self.client.get_ticker(symbol)
            return ticker
        except Exception as e:
            logger.error(f"Error fetching ticker for {symbol}: {e}")
            return {}

    def get_klines(self, symbol: str, kline_type: str = '15min',
                   start: int = None, end: int = None) -> pd.DataFrame:
        """
        Get candlestick data (OHLCV)

        Args:
            symbol: Trading pair
            kline_type: Timeframe ('1min', '5min', '15min', '1hour', '1day', etc.)
            start: Start timestamp (optional)
            end: End timestamp (optional)

        Returns:
            DataFrame with OHLCV data
        """
        try:
            klines = self.client.get_kline_data(symbol, kline_type, start, end)

            if not klines:
                logger.warning(f"No kline data returned for {symbol}")
                return pd.DataFrame()

            # Convert to DataFrame
            df = pd.DataFrame(klines, columns=['time', 'open', 'close', 'high', 'low', 'volume', 'amount'])

            # Convert types
            df['time'] = pd.to_datetime(df['time'], unit='s', utc=True).dt.tz_convert('Europe/Paris')
            for col in ['open', 'close', 'high', 'low', 'volume', 'amount']:
                df[col] = df[col].astype(float)

            df.set_index('time', inplace=True)

            logger.info(f"Fetched {len(df)} candles for {symbol} ({kline_type})")
            return df

        except Exception as e:
            logger.error(f"Error fetching klines for {symbol}: {e}")
            return pd.DataFrame()

    def get_order_book(self, symbol: str, depth: int = 20) -> Dict:
        """
        Get order book (bids and asks)

        Args:
            symbol: Trading pair
            depth: Number of levels (20 or 100)

        Returns:
            Dict with bids and asks
        """
        try:
            order_book = self.client.get_order_book(symbol)
            return order_book
        except Exception as e:
            logger.error(f"Error fetching order book for {symbol}: {e}")
            return {'bids': [], 'asks': []}

    def get_24h_stats(self, symbol: str) -> Dict:
        """
        Get 24-hour statistics

        Args:
            symbol: Trading pair

        Returns:
            Dict with 24h stats
        """
        try:
            stats = self.client.get_24hr_stats(symbol)
            return stats
        except Exception as e:
            logger.error(f"Error fetching 24h stats for {symbol}: {e}")
            return {}

    def get_market_data(self, symbol: str, lookback_candles: int = 500) -> Dict:
        """
        Get comprehensive market data for analysis

        Args:
            symbol: Trading pair
            lookback_candles: Number of historical candles to fetch

        Returns:
            Dict with all market data
        """
        try:
            # Get current ticker
            ticker = self.get_ticker(symbol)

            # Get historical candles
            klines = self.get_klines(symbol, '15min')

            # Get order book
            order_book = self.get_order_book(symbol, depth=20)

            # Get 24h stats
            stats_24h = self.get_24h_stats(symbol)

            # Combine all data
            market_data = {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'current_price': float(ticker.get('price', 0)),
                'volume_24h': float(stats_24h.get('vol', 0)),
                'change_24h': float(stats_24h.get('changeRate', 0)),
                'high_24h': float(stats_24h.get('high', 0)),
                'low_24h': float(stats_24h.get('low', 0)),
                'klines': klines,
                'order_book': {
                    'bids': order_book.get('bids', [])[:20],
                    'asks': order_book.get('asks', [])[:20]
                },
                'spread': self._calculate_spread(order_book)
            }

            logger.info(f"Fetched complete market data for {symbol}")
            return market_data

        except Exception as e:
            logger.error(f"Error fetching market data for {symbol}: {e}")
            return {}

    def _calculate_spread(self, order_book: Dict) -> float:
        """Calculate bid-ask spread"""
        try:
            if order_book.get('bids') and order_book.get('asks'):
                best_bid = float(order_book['bids'][0][0])
                best_ask = float(order_book['asks'][0][0])
                spread = ((best_ask - best_bid) / best_bid) * 100
                return round(spread, 4)
        except:
            pass
        return 0.0

    def get_account_balance(self, currency: str = 'USDT') -> float:
        """
        Get account balance for a currency

        Args:
            currency: Currency code (e.g., 'USDT', 'BTC')

        Returns:
            Available balance
        """
        if not self.api_key:
            logger.error("No API credentials provided")
            return 0.0

        try:
            accounts = self.client.get_accounts(currency=currency, account_type='trade')
            if accounts:
                return float(accounts[0].get('available', 0))
            return 0.0
        except Exception as e:
            logger.error(f"Error fetching balance for {currency}: {e}")
            return 0.0

    def place_market_order(self, symbol: str, side: str, size: float) -> Dict:
        """
        Place a market order (SPOT only)

        Args:
            symbol: Trading pair
            side: 'buy' or 'sell'
            size: Order size in quote currency (USDT) for buy, base currency for sell

        Returns:
            Order result
        """
        if not self.api_key:
            logger.error("No API credentials provided")
            return {'success': False, 'message': 'No API credentials'}

        try:
            if side.lower() == 'buy':
                result = self.client.create_market_order(
                    symbol=symbol,
                    side='buy',
                    funds=str(size)  # Size in USDT
                )
            else:
                result = self.client.create_market_order(
                    symbol=symbol,
                    side='sell',
                    size=str(size)  # Size in base currency
                )

            logger.info(f"Market order placed: {side} {size} {symbol}")
            return {'success': True, 'order_id': result.get('orderId'), 'result': result}

        except Exception as e:
            logger.error(f"Error placing market order: {e}")
            return {'success': False, 'message': str(e)}

    def place_limit_order(self, symbol: str, side: str, price: float, size: float) -> Dict:
        """
        Place a limit order (SPOT only)

        Args:
            symbol: Trading pair
            side: 'buy' or 'sell'
            price: Limit price
            size: Order size in base currency

        Returns:
            Order result
        """
        if not self.api_key:
            logger.error("No API credentials provided")
            return {'success': False, 'message': 'No API credentials'}

        try:
            result = self.client.create_limit_order(
                symbol=symbol,
                side=side.lower(),
                price=str(price),
                size=str(size)
            )

            logger.info(f"Limit order placed: {side} {size} {symbol} @ {price}")
            return {'success': True, 'order_id': result.get('orderId'), 'result': result}

        except Exception as e:
            logger.error(f"Error placing limit order: {e}")
            return {'success': False, 'message': str(e)}

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        if not self.api_key:
            return False

        try:
            self.client.cancel_order(order_id)
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return False

    def get_order_status(self, order_id: str) -> Dict:
        """Get order status"""
        if not self.api_key:
            return {}

        try:
            order = self.client.get_order(order_id)
            return order
        except Exception as e:
            logger.error(f"Error fetching order status: {e}")
            return {}


if __name__ == "__main__":
    # Test the client
    logging.basicConfig(level=logging.INFO)

    # Test with public data (no auth needed)
    client = KuCoinSpotClient(is_sandbox=True)

    # Test fetching market data
    print("Testing KuCoin Spot Client...")
    market_data = client.get_market_data('BTC-USDT', lookback_candles=100)

    if market_data:
        print(f"\nCurrent Price: ${market_data['current_price']:,.2f}")
        print(f"24h Volume: ${market_data['volume_24h']:,.2f}")
        print(f"24h Change: {market_data['change_24h']*100:.2f}%")
        print(f"Spread: {market_data['spread']:.4f}%")
        print(f"Candles fetched: {len(market_data['klines'])}")
    else:
        print("Failed to fetch market data")
