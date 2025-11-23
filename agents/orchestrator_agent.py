"""
Orchestrator Agent - Main coordinator for all trading agents
"""

from google.cloud import aiplatform
from typing import Dict, List, Any
import asyncio
import logging
import json


class OrchestratorAgent:
    """
    Main orchestrator agent responsible for coordinating all other agents
    and making final trading decisions
    """

    def __init__(self, config: Dict):
        """
        Initialize the orchestrator agent

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.model = config.get('vertex_ai', {}).get('model', 'gemini-2.5-pro')
        self.agents_registry = {}
        self.logger = logging.getLogger(__name__)
        self.initialize_vertex_ai()

    def initialize_vertex_ai(self):
        """Initialize Google Vertex AI"""
        try:
            aiplatform.init(
                project=self.config.get('vertex_ai', {}).get('project_id'),
                location=self.config.get('vertex_ai', {}).get('location', 'us-central1')
            )
            self.logger.info("Vertex AI initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Vertex AI: {str(e)}")
            raise

    async def coordinate_trading_decision(self, market_data: Dict) -> Dict:
        """
        Coordinate trading decision between all agents

        Args:
            market_data: Market analysis data

        Returns:
            Dict containing the final trading decision
        """
        try:
            # Gather analyses from different agents
            tasks = []

            if 'market_analysis' in self.agents_registry:
                tasks.append(self.get_technical_analysis(market_data))

            if 'sentiment' in self.agents_registry:
                tasks.append(self.get_sentiment_analysis(market_data))

            if 'risk_management' in self.agents_registry:
                tasks.append(self.get_risk_assessment(market_data))

            # Wait for all analyses
            analyses = await asyncio.gather(*tasks, return_exceptions=True)

            # Filter out exceptions
            valid_analyses = [a for a in analyses if not isinstance(a, Exception)]

            # Make final decision
            decision = await self.make_final_decision(valid_analyses, market_data)

            return decision

        except Exception as e:
            self.logger.error(f"Error in coordinate_trading_decision: {str(e)}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reason': f'Error: {str(e)}'
            }

    async def get_technical_analysis(self, data: Dict) -> Dict:
        """Get technical analysis from market analysis agent"""
        try:
            return await self.agents_registry['market_analysis'].analyze(
                data.get('symbol', 'BTC-USDT'),
                data.get('timeframe', '15min')
            )
        except Exception as e:
            self.logger.error(f"Error getting technical analysis: {str(e)}")
            return {'error': str(e)}

    async def get_sentiment_analysis(self, data: Dict) -> Dict:
        """Get sentiment analysis (placeholder for future implementation)"""
        # TODO: Implement sentiment analysis agent
        return {
            'sentiment': 'neutral',
            'score': 0.5
        }

    async def get_risk_assessment(self, data: Dict) -> Dict:
        """Get risk assessment from risk management agent"""
        try:
            if 'risk_management' not in self.agents_registry:
                return {'risk_score': 50}
            return await self.agents_registry['risk_management'].get_current_risk_state()
        except Exception as e:
            self.logger.error(f"Error getting risk assessment: {str(e)}")
            return {'error': str(e)}

    async def make_final_decision(self, analyses: List[Dict], market_data: Dict) -> Dict:
        """
        Make final trading decision based on all analyses

        Args:
            analyses: List of analysis results from different agents
            market_data: Current market data

        Returns:
            Dict containing final trading decision
        """
        try:
            # Extract technical analysis
            technical = next((a for a in analyses if 'recommendation' in a), {})

            if not technical or 'error' in technical:
                return {
                    'action': 'HOLD',
                    'confidence': 0,
                    'reason': 'Insufficient technical analysis'
                }

            recommendation = technical.get('recommendation', 'HOLD')
            signals = technical.get('signals', {})
            confidence = signals.get('confidence', 0)
            current_price = technical.get('current_price', 0)

            # Decision logic
            if confidence < 60:
                return {
                    'action': 'HOLD',
                    'confidence': confidence,
                    'reason': 'Confidence too low',
                    'symbol': market_data.get('symbol', 'BTC-USDT'),
                    'entry_price': current_price
                }

            # Map recommendation to action
            action_map = {
                'STRONG_BUY': 'BUY',
                'BUY': 'BUY',
                'STRONG_SELL': 'SELL',
                'SELL': 'SELL',
                'HOLD': 'HOLD'
            }

            action = action_map.get(recommendation, 'HOLD')

            # Calculate position size based on confidence
            base_size = self.config.get('trading', {}).get('min_trade_size', 10)
            max_size = self.config.get('trading', {}).get('max_trade_size', 1000)
            size = min(base_size * (confidence / 50), max_size)

            # Get ATR for stop loss calculation
            atr = technical.get('indicators', {}).get('atr')
            if atr is not None and hasattr(atr, 'iloc'):
                atr_value = float(atr.iloc[-1])
            else:
                atr_value = current_price * 0.02  # 2% default

            decision = {
                'action': action,
                'confidence': confidence,
                'symbol': market_data.get('symbol', 'BTC-USDT'),
                'size': round(size, 2),
                'entry_price': current_price,
                'atr': atr_value,
                'reasoning': f"{recommendation} signal with {confidence:.1f}% confidence"
            }

            self.logger.info(f"Trading decision: {decision}")
            return decision

        except Exception as e:
            self.logger.error(f"Error in make_final_decision: {str(e)}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reason': f'Error: {str(e)}'
            }

    def register_agent(self, name: str, agent):
        """Register an agent with the orchestrator"""
        self.agents_registry[name] = agent
        self.logger.info(f"Registered agent: {name}")
