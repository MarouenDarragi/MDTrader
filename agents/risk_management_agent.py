"""
Risk Management Agent - Portfolio and risk assessment
"""

import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass
import logging


@dataclass
class RiskProfile:
    """Risk profile for portfolio management"""
    max_position_size: float = 0.1  # 10% of portfolio
    max_daily_loss: float = 0.02  # 2% daily loss
    max_drawdown: float = 0.05  # 5% maximum drawdown
    risk_reward_ratio: float = 2.0  # Risk/reward ratio 1:2
    max_open_positions: int = 5
    correlation_threshold: float = 0.7


class RiskManagementAgent:
    """
    Agent responsible for risk management and portfolio monitoring
    """

    def __init__(self, config: Dict):
        """
        Initialize risk management agent

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.risk_config = config.get('risk', {})
        self.risk_profile = self.load_risk_profile()
        self.portfolio_state = {}
        self.daily_pnl = 0
        self.open_positions = []
        self.logger = logging.getLogger(__name__)
        self.starting_balance = self.get_portfolio_value()

    def load_risk_profile(self) -> RiskProfile:
        """Load risk profile from configuration"""
        return RiskProfile(
            max_position_size=self.risk_config.get('max_position_size', 0.1),
            max_daily_loss=self.risk_config.get('max_daily_loss', 0.02),
            max_drawdown=self.risk_config.get('max_drawdown', 0.05),
            risk_reward_ratio=self.risk_config.get('risk_reward_ratio', 2.0),
            max_open_positions=self.risk_config.get('max_open_positions', 5),
            correlation_threshold=self.risk_config.get('correlation_threshold', 0.7)
        )

    async def assess(self, trade_proposal: Dict) -> Dict:
        """
        Assess risk for a proposed trade

        Args:
            trade_proposal: Proposed trade details

        Returns:
            Dict containing risk assessment and approval
        """
        assessment = {
            'approved': False,
            'position_size': 0,
            'stop_loss': 0,
            'take_profit': 0,
            'risk_score': 0,
            'reasons': []
        }

        try:
            # Check daily limits
            if not self.check_daily_limits():
                assessment['reasons'].append("Daily loss limit reached")
                return assessment

            # Check maximum open positions
            if len(self.open_positions) >= self.risk_profile.max_open_positions:
                assessment['reasons'].append("Maximum open positions reached")
                return assessment

            # Calculate optimal position size
            position_size = self.calculate_position_size(trade_proposal)

            if position_size == 0:
                assessment['reasons'].append("Position size too small")
                return assessment

            # Calculate stop loss and take profit levels
            stop_loss, take_profit = self.calculate_risk_levels(trade_proposal)

            # Verify risk/reward ratio
            risk_reward = self.calculate_risk_reward_ratio(
                trade_proposal.get('entry_price', 0),
                stop_loss,
                take_profit
            )

            if risk_reward < self.risk_profile.risk_reward_ratio:
                assessment['reasons'].append(f"Risk/Reward ratio too low: {risk_reward:.2f}")
                return assessment

            # Check correlation with existing positions
            correlation_risk = await self.check_correlation_risk(trade_proposal)
            if correlation_risk > self.risk_profile.correlation_threshold:
                assessment['reasons'].append("High correlation with existing positions")
                return assessment

            # Calculate overall risk score
            risk_score = self.calculate_risk_score(
                position_size,
                risk_reward,
                correlation_risk,
                trade_proposal.get('confidence', 50)
            )

            # Final approval
            if risk_score < 70:  # Risk threshold
                assessment['approved'] = True
                assessment['position_size'] = position_size
                assessment['stop_loss'] = stop_loss
                assessment['take_profit'] = take_profit
                assessment['risk_score'] = risk_score
                assessment['reasons'].append("Risk assessment passed")
            else:
                assessment['reasons'].append(f"Risk score too high: {risk_score:.0f}")

        except Exception as e:
            self.logger.error(f"Error in risk assessment: {str(e)}")
            assessment['reasons'].append(f"Error: {str(e)}")

        return assessment

    def check_daily_limits(self) -> bool:
        """Check if daily loss limits are exceeded"""
        portfolio_value = self.get_portfolio_value()
        max_loss = self.risk_profile.max_daily_loss * portfolio_value
        return abs(self.daily_pnl) < max_loss

    def calculate_position_size(self, trade: Dict) -> float:
        """
        Calculate optimal position size using Kelly Criterion

        Args:
            trade: Trade details including confidence

        Returns:
            Position size in USDT
        """
        try:
            portfolio_value = self.get_portfolio_value()
            confidence = trade.get('confidence', 50) / 100

            # Simplified Kelly Criterion
            win_rate = confidence
            avg_win = 0.015  # Expected 1.5% profit
            avg_loss = 0.005  # Expected 0.5% loss

            kelly_fraction = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win
            kelly_fraction = max(0, min(kelly_fraction, 0.25))  # Max 25%

            # Apply safety factor
            safety_factor = 0.4  # Use 40% of Kelly
            position_fraction = kelly_fraction * safety_factor

            # Apply maximum position size limit
            position_fraction = min(position_fraction, self.risk_profile.max_position_size)

            # Calculate dollar value
            position_size = portfolio_value * position_fraction

            # Check minimum trade size
            min_trade_size = self.config.get('trading', {}).get('min_trade_size', 10)
            if position_size < min_trade_size:
                return 0

            return round(position_size, 2)

        except Exception as e:
            self.logger.error(f"Error calculating position size: {str(e)}")
            return 0

    def calculate_risk_levels(self, trade: Dict) -> tuple:
        """
        Calculate stop loss and take profit levels

        Args:
            trade: Trade details

        Returns:
            Tuple of (stop_loss, take_profit)
        """
        try:
            entry_price = trade.get('entry_price', 0)
            atr = trade.get('atr', entry_price * 0.02)  # Default 2% if ATR not available

            # Stop Loss: 1.5 ATR
            stop_loss_distance = atr * 1.5

            # Take Profit: 3 ATR (1:2 ratio)
            take_profit_distance = atr * 3

            action = trade.get('action', 'BUY')

            if action == 'BUY':
                stop_loss = entry_price - stop_loss_distance
                take_profit = entry_price + take_profit_distance
            else:  # SELL
                stop_loss = entry_price + stop_loss_distance
                take_profit = entry_price - take_profit_distance

            return round(stop_loss, 8), round(take_profit, 8)

        except Exception as e:
            self.logger.error(f"Error calculating risk levels: {str(e)}")
            return 0, 0

    def calculate_risk_reward_ratio(self, entry: float, stop: float, target: float) -> float:
        """Calculate risk/reward ratio"""
        try:
            risk = abs(entry - stop)
            reward = abs(target - entry)

            if risk == 0:
                return 0

            return reward / risk

        except:
            return 0

    async def check_correlation_risk(self, trade: Dict) -> float:
        """
        Check correlation risk with open positions

        Args:
            trade: Proposed trade

        Returns:
            Correlation risk score (0-1)
        """
        try:
            if not self.open_positions:
                return 0

            symbol = trade.get('symbol', '')
            base_currency = symbol.split('-')[0] if '-' in symbol else ''

            correlation_sum = 0
            for position in self.open_positions:
                pos_symbol = position.get('symbol', '')

                # High correlation if same base currency
                if base_currency in pos_symbol:
                    correlation_sum += 0.8

                # Medium correlation if same quote currency
                elif '-' in pos_symbol and '-' in symbol:
                    if pos_symbol.split('-')[1] == symbol.split('-')[1]:
                        correlation_sum += 0.3

            return min(correlation_sum / len(self.open_positions), 1.0)

        except Exception as e:
            self.logger.error(f"Error checking correlation: {str(e)}")
            return 0

    def calculate_risk_score(self, position_size: float, risk_reward: float,
                           correlation: float, confidence: float) -> float:
        """
        Calculate overall risk score (0-100, lower is better)

        Args:
            position_size: Position size in USDT
            risk_reward: Risk/reward ratio
            correlation: Correlation with existing positions
            confidence: Trade confidence percentage

        Returns:
            Risk score (0-100)
        """
        try:
            # Weights for each factor
            weights = {
                'position': 0.25,
                'risk_reward': 0.25,
                'correlation': 0.25,
                'confidence': 0.25
            }

            # Normalize values
            portfolio_value = self.get_portfolio_value()
            position_risk = (position_size / portfolio_value) * 100 if portfolio_value > 0 else 100
            rr_score = max(0, 100 - (risk_reward * 20))  # Higher RR = lower risk
            correlation_score = correlation * 100
            confidence_score = 100 - confidence

            # Calculate weighted risk score
            risk_score = (
                position_risk * weights['position'] +
                rr_score * weights['risk_reward'] +
                correlation_score * weights['correlation'] +
                confidence_score * weights['confidence']
            )

            return min(risk_score, 100)

        except Exception as e:
            self.logger.error(f"Error calculating risk score: {str(e)}")
            return 100

    def get_portfolio_value(self) -> float:
        """
        Get current portfolio value

        Returns:
            Portfolio value in USDT
        """
        # This should connect to KuCoin API to get actual balance
        # For now, return configured or default value
        return self.portfolio_state.get('total_value', 10000)

    def set_portfolio_value(self, value: float):
        """Set portfolio value"""
        self.portfolio_state['total_value'] = value
        if self.starting_balance == 0:
            self.starting_balance = value

    def update_portfolio_state(self, trade_result: Dict):
        """
        Update portfolio state after a trade

        Args:
            trade_result: Trade execution result
        """
        try:
            if trade_result.get('status') == 'filled':
                position = {
                    'symbol': trade_result.get('symbol'),
                    'side': trade_result.get('side'),
                    'size': trade_result.get('size'),
                    'entry_price': trade_result.get('price'),
                    'timestamp': trade_result.get('timestamp')
                }
                self.open_positions.append(position)

                # Update PnL if available
                if 'pnl' in trade_result:
                    self.daily_pnl += trade_result['pnl']

                self.logger.info(f"Portfolio updated: {len(self.open_positions)} open positions")

        except Exception as e:
            self.logger.error(f"Error updating portfolio state: {str(e)}")

    def close_position(self, symbol: str):
        """Close a position"""
        self.open_positions = [p for p in self.open_positions if p.get('symbol') != symbol]

    def reset_daily_pnl(self):
        """Reset daily PnL (call at start of each day)"""
        self.daily_pnl = 0

    def get_risk_metrics(self) -> Dict:
        """
        Get current risk metrics

        Returns:
            Dict containing risk metrics
        """
        portfolio_value = self.get_portfolio_value()

        return {
            'portfolio_value': portfolio_value,
            'daily_pnl': self.daily_pnl,
            'daily_pnl_percentage': (self.daily_pnl / portfolio_value * 100) if portfolio_value > 0 else 0,
            'open_positions': len(self.open_positions),
            'max_positions': self.risk_profile.max_open_positions,
            'risk_utilization': (len(self.open_positions) / self.risk_profile.max_open_positions * 100),
            'drawdown': ((self.starting_balance - portfolio_value) / self.starting_balance * 100) if self.starting_balance > 0 else 0
        }

    async def get_current_risk_state(self) -> Dict:
        """Get current risk state for decision making"""
        return {
            'open_positions_count': len(self.open_positions),
            'daily_pnl': self.daily_pnl,
            'portfolio_value': self.get_portfolio_value(),
            'risk_capacity': self.risk_profile.max_open_positions - len(self.open_positions)
        }
