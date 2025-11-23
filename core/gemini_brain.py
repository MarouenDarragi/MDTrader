"""
Gemini Trading Brain - Pattern Discovery & Decision Making
Uses Google Gemini Flash 2.5 (FREE tier) exclusivelyyy for market analysis
"""

import os
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime
import google.generativeai as genai

logger = logging.getLogger(__name__)


class GeminiTradingBrain:
    """
    AI Brain using Google Gemini Flash 2.5 for:
    - Pattern discovery (beyond classical indicators)
    - Market microstructure analysis
    - Autonomous trading decisions
    """

    def __init__(self, api_key: str = None, model: str = "gemini-2.5-flash"):
        """
        Initialize Gemini Trading Brain

        Args:
            api_key: Google Gemini API key
            model: Gemini model to use (default: gemini-2.5-flash for speed)
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')

        if not self.api_key:
            raise ValueError("Gemini API key required. Set GEMINI_API_KEY environment variable.")

        # Configure Gemini
        genai.configure(api_key=self.api_key)

        # Initialize model with optimized settings for trading
        self.model = genai.GenerativeModel(
            model_name=model,
            generation_config={
                'temperature': 0.3,  # Lower = more deterministic for trading
                'top_p': 0.8,
                'top_k': 40,
                'max_output_tokens': 8192,
            }
        )

        # Safety settings (minimal for speed)
        self.safety_settings = [
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"}
        ]

        logger.info(f"Gemini Trading Brain initialized with model: {model}")

    def discover_patterns(self, market_data: Dict) -> Dict:
        """
        Discover non-conventional patterns in market data

        Args:
            market_data: Complete market data including OHLCV, order book, volume

        Returns:
            Dict with discovered patterns and confidence scores
        """
        # Prepare market data summary for Gemini
        data_summary = self._prepare_market_summary(market_data)

        prompt = f"""
You are an advanced pattern recognition system analyzing crypto markets.
Your job: Find NON-CONVENTIONAL patterns that others miss.

MARKET DATA ({market_data['symbol']}):
{data_summary}

ANALYSIS REQUIRED:

1. HIDDEN PATTERNS
   - Find subtle repetitions in price action
   - Identify sequences that precede moves
   - Detect anomalies in volume distribution
   - Spot temporal correlations

2. MICROSTRUCTURE PATTERNS
   - Analyze order book imbalances
   - Identify accumulation/distribution footprints
   - Detect large player activity
   - Find significant bid/ask imbalances

3. TEMPORAL PATTERNS
   - Recurring cycles (hourly, daily patterns)
   - Pre-event patterns
   - Invisible momentum shifts
   - Consolidation before breakouts

4. VOLUME PATTERNS
   - Volume profile anomalies
   - Directional order flow
   - Sudden liquidity changes
   - Smart money movements

IMPORTANT:
- Ignore classic indicators (RSI, MACD, MA)
- Look for what others don't see
- Focus on patterns with statistical edge
- Be specific and actionable

RETURN JSON FORMAT:
{{
  "patterns_found": [
    {{
      "name": "pattern_name",
      "description": "detailed_description",
      "confidence": 0-100,
      "statistical_edge": "percentage or description",
      "entry_conditions": "specific conditions",
      "expected_outcome": "expected result",
      "time_horizon": "minutes/hours"
    }}
  ],
  "immediate_opportunity": {{
    "exists": true/false,
    "action": "BUY/SELL/WAIT",
    "confidence": 0-100,
    "reasoning": "clear explanation"
  }}
}}
"""

        try:
            response = self.model.generate_content(
                prompt,
                safety_settings=self.safety_settings
            )

            # Parse response
            result = self._parse_json_response(response.text)

            logger.info(f"Pattern discovery completed for {market_data['symbol']}")
            return result

        except Exception as e:
            logger.error(f"Error in pattern discovery: {e}")
            return self._empty_pattern_response()

    def analyze_and_decide(self, market_data: Dict, capital: float = 10000,
                          open_positions: int = 0) -> Dict:
        """
        Complete analysis and trading decision in one call

        Args:
            market_data: Market data for analysis
            capital: Available capital in USDT
            open_positions: Number of currently open positions

        Returns:
            Complete trading decision with entry, stop loss, take profit
        """
        data_summary = self._prepare_market_summary(market_data)

        prompt = f"""
You are an autonomous trading system managing ${capital:,.2f} on KuCoin SPOT.
You must analyze, decide, and plan in ONE comprehensive analysis.

CURRENT MARKET DATA ({market_data['symbol']}):
{data_summary}

PORTFOLIO STATE:
- Capital: ${capital:,.2f} USDT
- Open Positions: {open_positions}/3 max
- Current Price: ${market_data.get('current_price', 0):,.2f}

DECISION PROCESS:

1. PATTERN DISCOVERY
   Find unique patterns beyond classic indicators

2. MARKET ANALYSIS
   - Current market structure
   - Order book analysis (bid/ask pressure)
   - Volume characteristics
   - Key support/resistance levels

3. RISK ASSESSMENT
   - Potential reward vs risk
   - Stop loss placement
   - Take profit targets
   - Position sizing

4. FINAL DECISION
   Make a clear BUY/SELL/HOLD decision

TRADING RULES:
- Max position: 10% of capital
- Stop loss: MANDATORY
- Risk/Reward minimum: 2:1
- Only trade with >70% confidence
- Max 3 positions simultaneously

RETURN JSON FORMAT:
{{
  "analysis": {{
    "patterns_detected": ["pattern1", "pattern2"],
    "market_structure": "trending/ranging/volatile",
    "order_book_pressure": "bullish/bearish/neutral",
    "volume_analysis": "description",
    "key_levels": {{
      "support": [price1, price2],
      "resistance": [price1, price2]
    }}
  }},
  "decision": {{
    "action": "BUY/SELL/HOLD",
    "confidence": 0-100,
    "reasoning": "clear explanation of decision"
  }},
  "execution": {{
    "entry_price": price,
    "position_size_usdt": amount,
    "stop_loss": price,
    "take_profit": [tp1, tp2, tp3],
    "strategy": "market/limit"
  }},
  "risk_metrics": {{
    "risk_reward_ratio": ratio,
    "max_loss_usdt": amount,
    "expected_profit_usdt": amount,
    "success_probability": percentage
  }}
}}
"""

        try:
            response = self.model.generate_content(
                prompt,
                safety_settings=self.safety_settings
            )

            # Parse response
            result = self._parse_json_response(response.text)

            logger.info(f"Analysis completed: {result['decision']['action']} {market_data['symbol']} "
                       f"(Confidence: {result['decision']['confidence']}%)")

            return result

        except Exception as e:
            logger.error(f"Error in analysis and decision: {e}")
            return self._empty_decision_response()

    def _prepare_market_summary(self, market_data: Dict) -> str:
        """
        Prepare a concise market data summary for Gemini

        Args:
            market_data: Raw market data

        Returns:
            Formatted string summary
        """
        try:
            klines = market_data.get('klines', None)

            summary = f"""
CURRENT STATE:
- Price: ${market_data.get('current_price', 0):,.2f}
- 24h Change: {market_data.get('change_24h', 0)*100:+.2f}%
- 24h Volume: ${market_data.get('volume_24h', 0):,.0f}
- 24h High: ${market_data.get('high_24h', 0):,.2f}
- 24h Low: ${market_data.get('low_24h', 0):,.2f}
- Spread: {market_data.get('spread', 0):.4f}%
"""

            # Add recent price action if available
            if klines is not None and len(klines) > 0:
                recent = klines.tail(10)
                summary += f"\nRECENT 10 CANDLES:\n"
                for idx, row in recent.iterrows():
                    summary += f"  {idx}: O:{row['open']:.2f} H:{row['high']:.2f} L:{row['low']:.2f} C:{row['close']:.2f} V:{row['volume']:.0f}\n"

            # Add order book summary
            order_book = market_data.get('order_book', {})
            if order_book.get('bids') and order_book.get('asks'):
                bids = order_book['bids'][:5]
                asks = order_book['asks'][:5]

                summary += "\nORDER BOOK (Top 5 levels):\n"
                summary += "ASKS:\n"
                for ask in reversed(asks):
                    summary += f"  {ask[0]}: {ask[1]}\n"
                summary += "---\n"
                summary += "BIDS:\n"
                for bid in bids:
                    summary += f"  {bid[0]}: {bid[1]}\n"

                # Calculate imbalance
                bid_volume = sum([float(b[1]) for b in bids])
                ask_volume = sum([float(a[1]) for a in asks])
                imbalance = (bid_volume - ask_volume) / (bid_volume + ask_volume) * 100
                summary += f"\nOrder Book Imbalance: {imbalance:+.2f}% ({'Bullish' if imbalance > 0 else 'Bearish'})\n"

            return summary

        except Exception as e:
            logger.error(f"Error preparing market summary: {e}")
            return "Error preparing market data"

    def _parse_json_response(self, response_text: str) -> Dict:
        """
        Parse JSON from Gemini response

        Args:
            response_text: Raw text response from Gemini

        Returns:
            Parsed JSON dict
        """
        try:
            # Try to find JSON in response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1

            if start_idx == -1 or end_idx == 0:
                logger.error("No JSON found in response")
                return {}

            json_str = response_text[start_idx:end_idx]
            result = json.loads(json_str)

            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            logger.debug(f"Response text: {response_text}")
            return {}
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return {}

    def _empty_pattern_response(self) -> Dict:
        """Return empty pattern response on error"""
        return {
            'patterns_found': [],
            'immediate_opportunity': {
                'exists': False,
                'action': 'WAIT',
                'confidence': 0,
                'reasoning': 'Error in analysis'
            }
        }

    def _empty_decision_response(self) -> Dict:
        """Return empty decision response on error"""
        return {
            'analysis': {
                'patterns_detected': [],
                'market_structure': 'unknown',
                'order_book_pressure': 'neutral',
                'volume_analysis': 'unavailable',
                'key_levels': {'support': [], 'resistance': []}
            },
            'decision': {
                'action': 'HOLD',
                'confidence': 0,
                'reasoning': 'Error in analysis - defaulting to HOLD'
            },
            'execution': {
                'entry_price': 0,
                'position_size_usdt': 0,
                'stop_loss': 0,
                'take_profit': [],
                'strategy': 'none'
            },
            'risk_metrics': {
                'risk_reward_ratio': 0,
                'max_loss_usdt': 0,
                'expected_profit_usdt': 0,
                'success_probability': 0
            }
        }


if __name__ == "__main__":
    # Test the Gemini Brain
    logging.basicConfig(level=logging.INFO)

    # Requires GEMINI_API_KEY environment variable
    try:
        brain = GeminiTradingBrain()

        # Test with sample market data
        sample_data = {
            'symbol': 'BTC-USDT',
            'current_price': 45000,
            'volume_24h': 1000000000,
            'change_24h': 0.025,
            'high_24h': 46000,
            'low_24h': 44000,
            'spread': 0.01,
            'order_book': {
                'bids': [[44999, 1.5], [44998, 2.0]],
                'asks': [[45001, 1.2], [45002, 1.8]]
            }
        }

        print("Testing Gemini Trading Brain...")
        print("\n1. Testing Pattern Discovery...")
        patterns = brain.discover_patterns(sample_data)
        print(json.dumps(patterns, indent=2))

        print("\n2. Testing Complete Analysis & Decision...")
        decision = brain.analyze_and_decide(sample_data, capital=10000, open_positions=0)
        print(json.dumps(decision, indent=2))

    except Exception as e:
        print(f"Error: {e}")
        print("Make sure to set GEMINI_API_KEY environment variable")
