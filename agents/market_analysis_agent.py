"""
Market Analysis Agent - Technical analysis and pattern recognition
"""

import pandas as pd
import numpy as np
from typing import Dict, List
import logging

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    logging.warning("TA-Lib not available. Some indicators will be calculated manually.")

from kucoin.client import Client


class MarketAnalysisAgent:
    """
    Agent specialized in technical analysis and pattern recognition
    """

    def __init__(self, config: Dict):
        """
        Initialize market analysis agent

        Args:
            config: Configuration dictionary
        """
        self.config = config
        kucoin_config = config.get('kucoin', {})
        # Initialize market client as None - will use execution agent's client if needed
        self.market_client = None
        self.indicators_config = self.load_indicators_config()
        self.logger = logging.getLogger(__name__)

    def load_indicators_config(self) -> Dict:
        """Load technical indicators configuration"""
        return self.config.get('indicators', {
            'rsi': {'period': 14, 'overbought': 70, 'oversold': 30},
            'macd': {'fast': 12, 'slow': 26, 'signal': 9},
            'bollinger_bands': {'period': 20, 'std_dev': 2},
            'ema': {'periods': [9, 21, 50, 200]},
            'atr': {'period': 14},
            'stochastic': {'fastk': 14, 'slowk': 3, 'slowd': 3}
        })

    async def analyze(self, symbol: str, timeframe: str = '15min') -> Dict:
        """
        Perform comprehensive market analysis

        Args:
            symbol: Trading pair symbol (e.g., 'BTC-USDT')
            timeframe: Timeframe for analysis (e.g., '15min')

        Returns:
            Dict containing complete analysis results
        """
        try:
            # Fetch historical data
            klines = await self.fetch_klines(symbol, timeframe)

            if not klines:
                return {'error': 'No market data available'}

            df = self.prepare_dataframe(klines)

            # Calculate indicators
            indicators = self.calculate_indicators(df)

            # Detect patterns
            patterns = self.detect_patterns(df)

            # Analyze volume
            volume_analysis = self.analyze_volume(df)

            # Find support and resistance levels
            levels = self.find_support_resistance(df)

            # Generate trading signals
            signals = self.generate_signals(indicators, patterns, volume_analysis)

            return {
                'symbol': symbol,
                'timeframe': timeframe,
                'current_price': float(df['close'].iloc[-1]),
                'indicators': indicators,
                'patterns': patterns,
                'volume_analysis': volume_analysis,
                'support_resistance': levels,
                'signals': signals,
                'recommendation': self.get_recommendation(signals)
            }

        except Exception as e:
            self.logger.error(f"Error in market analysis: {str(e)}")
            return {'error': str(e)}

    async def fetch_klines(self, symbol: str, timeframe: str, limit: int = 200) -> List:
        """
        Fetch candlestick data from KuCoin

        Args:
            symbol: Trading pair symbol
            timeframe: Timeframe for candles
            limit: Number of candles to fetch

        Returns:
            List of kline data
        """
        try:
            # For now, return empty list if no client
            # This allows system to run without real API connection for testing
            if not self.market_client:
                self.logger.warning("KuCoin client not initialized, using mock data")
                return []

            # Convert timeframe to KuCoin format
            timeframe_map = {
                '1min': '1min',
                '5min': '5min',
                '15min': '15min',
                '30min': '30min',
                '1hour': '1hour',
                '4hour': '4hour',
                '1day': '1day'
            }

            kc_timeframe = timeframe_map.get(timeframe, '15min')

            # Fetch klines using Client
            klines = self.market_client.get_kline_data(symbol, kc_timeframe)

            return klines[:limit] if klines else []

        except Exception as e:
            self.logger.error(f"Error fetching klines: {str(e)}")
            return []

    def prepare_dataframe(self, klines: List) -> pd.DataFrame:
        """
        Prepare DataFrame from kline data

        Args:
            klines: Raw kline data

        Returns:
            Formatted DataFrame
        """
        df = pd.DataFrame(klines)

        # KuCoin returns: [time, open, close, high, low, volume, turnover]
        df.columns = ['time', 'open', 'close', 'high', 'low', 'volume', 'amount']

        # Convert types
        for col in ['open', 'close', 'high', 'low', 'volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        df.sort_index(inplace=True)

        return df

    def calculate_indicators(self, df: pd.DataFrame) -> Dict:
        """
        Calculate all technical indicators

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dict containing all indicators
        """
        indicators = {}

        try:
            close = df['close'].values
            high = df['high'].values
            low = df['low'].values
            volume = df['volume'].values

            # RSI
            indicators['rsi'] = self.calculate_rsi(close, self.indicators_config['rsi']['period'])

            # MACD
            macd_data = self.calculate_macd(
                close,
                self.indicators_config['macd']['fast'],
                self.indicators_config['macd']['slow'],
                self.indicators_config['macd']['signal']
            )
            indicators['macd'] = macd_data

            # Bollinger Bands
            bb_data = self.calculate_bollinger_bands(
                close,
                self.indicators_config['bollinger_bands']['period'],
                self.indicators_config['bollinger_bands']['std_dev']
            )
            indicators['bb'] = bb_data

            # EMAs
            indicators['ema'] = {}
            for period in self.indicators_config['ema']['periods']:
                indicators['ema'][f'ema{period}'] = self.calculate_ema(close, period)

            # ATR
            indicators['atr'] = self.calculate_atr(
                high, low, close,
                self.indicators_config['atr']['period']
            )

            # Stochastic
            stoch_data = self.calculate_stochastic(
                high, low, close,
                self.indicators_config['stochastic']['fastk'],
                self.indicators_config['stochastic']['slowk'],
                self.indicators_config['stochastic']['slowd']
            )
            indicators['stoch'] = stoch_data

            # Volume indicators
            indicators['obv'] = self.calculate_obv(close, volume)
            indicators['adx'] = self.calculate_adx(high, low, close)

        except Exception as e:
            self.logger.error(f"Error calculating indicators: {str(e)}")

        return indicators

    def calculate_rsi(self, close: np.ndarray, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        if TALIB_AVAILABLE:
            return pd.Series(talib.RSI(close, timeperiod=period))

        # Manual calculation
        delta = pd.Series(close).diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_macd(self, close: np.ndarray, fast: int, slow: int, signal: int) -> Dict:
        """Calculate MACD indicator"""
        if TALIB_AVAILABLE:
            macd, signal_line, hist = talib.MACD(close, fastperiod=fast, slowperiod=slow, signalperiod=signal)
            return {
                'macd': pd.Series(macd),
                'signal': pd.Series(signal_line),
                'histogram': pd.Series(hist)
            }

        # Manual calculation
        close_series = pd.Series(close)
        ema_fast = close_series.ewm(span=fast, adjust=False).mean()
        ema_slow = close_series.ewm(span=slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line

        return {
            'macd': macd,
            'signal': signal_line,
            'histogram': histogram
        }

    def calculate_bollinger_bands(self, close: np.ndarray, period: int, std_dev: float) -> Dict:
        """Calculate Bollinger Bands"""
        if TALIB_AVAILABLE:
            upper, middle, lower = talib.BBANDS(close, timeperiod=period, nbdevup=std_dev, nbdevdn=std_dev)
            return {
                'upper': pd.Series(upper),
                'middle': pd.Series(middle),
                'lower': pd.Series(lower)
            }

        # Manual calculation
        close_series = pd.Series(close)
        middle = close_series.rolling(window=period).mean()
        std = close_series.rolling(window=period).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)

        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }

    def calculate_ema(self, close: np.ndarray, period: int) -> pd.Series:
        """Calculate EMA"""
        if TALIB_AVAILABLE:
            return pd.Series(talib.EMA(close, timeperiod=period))

        return pd.Series(close).ewm(span=period, adjust=False).mean()

    def calculate_atr(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int) -> pd.Series:
        """Calculate ATR (Average True Range)"""
        if TALIB_AVAILABLE:
            return pd.Series(talib.ATR(high, low, close, timeperiod=period))

        # Manual calculation
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)

        tr1 = high_series - low_series
        tr2 = abs(high_series - close_series.shift())
        tr3 = abs(low_series - close_series.shift())

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()

        return atr

    def calculate_stochastic(self, high: np.ndarray, low: np.ndarray, close: np.ndarray,
                            fastk: int, slowk: int, slowd: int) -> Dict:
        """Calculate Stochastic Oscillator"""
        if TALIB_AVAILABLE:
            slowk_values, slowd_values = talib.STOCH(
                high, low, close,
                fastk_period=fastk,
                slowk_period=slowk,
                slowd_period=slowd
            )
            return {
                'slowk': pd.Series(slowk_values),
                'slowd': pd.Series(slowd_values)
            }

        # Manual calculation
        close_series = pd.Series(close)
        low_series = pd.Series(low)
        high_series = pd.Series(high)

        lowest_low = low_series.rolling(window=fastk).min()
        highest_high = high_series.rolling(window=fastk).max()

        fastk_values = 100 * ((close_series - lowest_low) / (highest_high - lowest_low))
        slowk_values = fastk_values.rolling(window=slowk).mean()
        slowd_values = slowk_values.rolling(window=slowd).mean()

        return {
            'slowk': slowk_values,
            'slowd': slowd_values
        }

    def calculate_obv(self, close: np.ndarray, volume: np.ndarray) -> pd.Series:
        """Calculate On-Balance Volume"""
        if TALIB_AVAILABLE:
            return pd.Series(talib.OBV(close, volume))

        close_series = pd.Series(close)
        volume_series = pd.Series(volume)

        obv = (volume_series * (~close_series.diff().le(0) * 2 - 1)).cumsum()
        return obv

    def calculate_adx(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14) -> pd.Series:
        """Calculate ADX (Average Directional Index)"""
        if TALIB_AVAILABLE:
            return pd.Series(talib.ADX(high, low, close, timeperiod=period))

        # Simplified ADX calculation
        return pd.Series([50] * len(close))  # Placeholder

    def detect_patterns(self, df: pd.DataFrame) -> Dict:
        """Detect chart patterns"""
        patterns = {}

        try:
            patterns['trend'] = self.detect_trend(df)
            patterns['breakout'] = self.detect_breakout(df)

            if TALIB_AVAILABLE:
                patterns['hammer'] = talib.CDLHAMMER(df['open'], df['high'], df['low'], df['close'])
                patterns['doji'] = talib.CDLDOJI(df['open'], df['high'], df['low'], df['close'])
                patterns['engulfing'] = talib.CDLENGULFING(df['open'], df['high'], df['low'], df['close'])

        except Exception as e:
            self.logger.error(f"Error detecting patterns: {str(e)}")

        return patterns

    def detect_trend(self, df: pd.DataFrame) -> str:
        """Detect overall trend"""
        try:
            ema_short = df['close'].ewm(span=20, adjust=False).mean()
            ema_long = df['close'].ewm(span=50, adjust=False).mean()

            if ema_short.iloc[-1] > ema_long.iloc[-1]:
                return "UPTREND"
            elif ema_short.iloc[-1] < ema_long.iloc[-1]:
                return "DOWNTREND"
            else:
                return "SIDEWAYS"
        except:
            return "UNKNOWN"

    def detect_breakout(self, df: pd.DataFrame, lookback: int = 20) -> Dict:
        """Detect price breakouts"""
        try:
            high_20 = df['high'].rolling(window=lookback).max()
            low_20 = df['low'].rolling(window=lookback).min()
            current_price = df['close'].iloc[-1]

            return {
                'resistance_breakout': current_price > high_20.iloc[-2],
                'support_breakdown': current_price < low_20.iloc[-2],
                'resistance_level': float(high_20.iloc[-1]),
                'support_level': float(low_20.iloc[-1])
            }
        except:
            return {}

    def analyze_volume(self, df: pd.DataFrame) -> Dict:
        """Analyze trading volume"""
        try:
            volume_ma = df['volume'].rolling(window=20).mean()
            current_volume = df['volume'].iloc[-1]

            return {
                'current': float(current_volume),
                'average': float(volume_ma.iloc[-1]),
                'ratio': float(current_volume / volume_ma.iloc[-1]) if volume_ma.iloc[-1] > 0 else 0,
                'increasing': current_volume > volume_ma.iloc[-1],
                'volume_trend': 'HIGH' if current_volume > 1.5 * volume_ma.iloc[-1] else 'NORMAL'
            }
        except:
            return {}

    def find_support_resistance(self, df: pd.DataFrame) -> Dict:
        """Find support and resistance levels"""
        try:
            pivot = (df['high'] + df['low'] + df['close']) / 3
            resistance1 = 2 * pivot - df['low']
            resistance2 = pivot + (df['high'] - df['low'])
            support1 = 2 * pivot - df['high']
            support2 = pivot - (df['high'] - df['low'])

            return {
                'pivot': float(pivot.iloc[-1]),
                'resistance': [float(resistance1.iloc[-1]), float(resistance2.iloc[-1])],
                'support': [float(support1.iloc[-1]), float(support2.iloc[-1])]
            }
        except:
            return {}

    def generate_signals(self, indicators: Dict, patterns: Dict, volume: Dict) -> Dict:
        """Generate trading signals from indicators"""
        signals = {
            'buy': [],
            'sell': [],
            'strength': 0,
            'confidence': 0
        }

        try:
            # RSI signals
            rsi = indicators.get('rsi')
            if rsi is not None and len(rsi) > 0:
                rsi_current = rsi.iloc[-1]
                if rsi_current < 30:
                    signals['buy'].append({'indicator': 'RSI', 'value': rsi_current, 'weight': 0.2})
                elif rsi_current > 70:
                    signals['sell'].append({'indicator': 'RSI', 'value': rsi_current, 'weight': 0.2})

            # MACD signals
            macd_data = indicators.get('macd', {})
            macd_hist = macd_data.get('histogram')
            if macd_hist is not None and len(macd_hist) > 1:
                if macd_hist.iloc[-1] > 0 and macd_hist.iloc[-2] <= 0:
                    signals['buy'].append({'indicator': 'MACD', 'value': 'Crossover', 'weight': 0.3})
                elif macd_hist.iloc[-1] < 0 and macd_hist.iloc[-2] >= 0:
                    signals['sell'].append({'indicator': 'MACD', 'value': 'Crossunder', 'weight': 0.3})

            # Trend signals
            trend = patterns.get('trend', 'UNKNOWN')
            if trend == 'UPTREND':
                signals['buy'].append({'indicator': 'Trend', 'value': 'Uptrend', 'weight': 0.15})
            elif trend == 'DOWNTREND':
                signals['sell'].append({'indicator': 'Trend', 'value': 'Downtrend', 'weight': 0.15})

            # Calculate signal strength
            buy_strength = sum([s['weight'] for s in signals['buy']])
            sell_strength = sum([s['weight'] for s in signals['sell']])

            signals['strength'] = buy_strength - sell_strength
            signals['confidence'] = min(abs(signals['strength']) * 100, 100)

        except Exception as e:
            self.logger.error(f"Error generating signals: {str(e)}")

        return signals

    def get_recommendation(self, signals: Dict) -> str:
        """Get final recommendation from signals"""
        strength = signals.get('strength', 0)

        if strength > 0.5:
            return "STRONG_BUY"
        elif strength > 0.2:
            return "BUY"
        elif strength < -0.5:
            return "STRONG_SELL"
        elif strength < -0.2:
            return "SELL"
        else:
            return "HOLD"
