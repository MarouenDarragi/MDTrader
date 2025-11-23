"""
Learning Engine - Learns from past trading decisions to improve future performance
Analyzes patterns, success rates, and provides recommendations
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta
from collections import defaultdict
import json

logger = logging.getLogger(__name__)


class LearningEngine:
    """
    Analyzes past trading decisions and learns what works:
    - Which patterns are most successful
    - Which confidence levels correlate with wins
    - Which market conditions lead to best trades
    - Provides recommendations for future decisions
    """

    def __init__(self, database):
        """
        Initialize learning engine

        Args:
            database: TradingDatabase instance
        """
        self.db = database
        self.insights = []

        logger.info("Learning Engine initialized")

    def analyze_all_patterns(self) -> Dict:
        """
        Analyze performance of all detected patterns

        Returns:
            Dict with pattern analysis
        """
        logger.info("Analyzing pattern performance...")

        # Get all closed trades with decisions
        trades = self.db.get_trade_history(status='CLOSED', limit=1000)

        if not trades:
            logger.warning("No closed trades to analyze")
            return {}

        pattern_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total_pnl': 0})

        for trade in trades:
            decision = self._get_decision_for_trade(trade['decision_id'])
            if not decision:
                continue

            patterns = json.loads(decision.get('patterns_detected', '[]'))

            for pattern in patterns:
                if trade['winning_trade']:
                    pattern_stats[pattern]['wins'] += 1
                else:
                    pattern_stats[pattern]['losses'] += 1

                pattern_stats[pattern]['total_pnl'] += trade.get('pnl', 0)

        # Calculate success rates
        pattern_analysis = {}
        for pattern, stats in pattern_stats.items():
            total = stats['wins'] + stats['losses']
            success_rate = (stats['wins'] / total * 100) if total > 0 else 0

            pattern_analysis[pattern] = {
                'success_rate': success_rate,
                'wins': stats['wins'],
                'losses': stats['losses'],
                'total_trades': total,
                'total_pnl': stats['total_pnl'],
                'average_pnl': stats['total_pnl'] / total if total > 0 else 0,
                'recommendation': self._get_pattern_recommendation(success_rate, total)
            }

        # Save insights
        for pattern, analysis in pattern_analysis.items():
            if analysis['total_trades'] >= 5:  # Only save if enough data
                self.db.save_learning_insight(
                    'PATTERN_ANALYSIS',
                    {
                        'pattern': pattern,
                        'success_rate': analysis['success_rate'],
                        'sample_size': analysis['total_trades'],
                        'recommendation': analysis['recommendation'],
                        **analysis
                    }
                )

        logger.info(f"Analyzed {len(pattern_analysis)} patterns")
        return pattern_analysis

    def analyze_confidence_levels(self) -> Dict:
        """Analyze which confidence levels lead to winning trades"""
        logger.info("Analyzing confidence level performance...")

        trades = self.db.get_trade_history(status='CLOSED', limit=1000)

        if not trades:
            return {}

        # Group by confidence ranges
        confidence_ranges = {
            '90-100%': {'wins': 0, 'losses': 0, 'total_pnl': 0},
            '80-89%': {'wins': 0, 'losses': 0, 'total_pnl': 0},
            '70-79%': {'wins': 0, 'losses': 0, 'total_pnl': 0},
            '60-69%': {'wins': 0, 'losses': 0, 'total_pnl': 0},
            'Below 60%': {'wins': 0, 'losses': 0, 'total_pnl': 0}
        }

        for trade in trades:
            decision = self._get_decision_for_trade(trade['decision_id'])
            if not decision:
                continue

            confidence = decision['confidence']

            # Determine range
            if confidence >= 90:
                range_key = '90-100%'
            elif confidence >= 80:
                range_key = '80-89%'
            elif confidence >= 70:
                range_key = '70-79%'
            elif confidence >= 60:
                range_key = '60-69%'
            else:
                range_key = 'Below 60%'

            if trade['winning_trade']:
                confidence_ranges[range_key]['wins'] += 1
            else:
                confidence_ranges[range_key]['losses'] += 1

            confidence_ranges[range_key]['total_pnl'] += trade.get('pnl', 0)

        # Calculate statistics
        confidence_analysis = {}
        for range_key, stats in confidence_ranges.items():
            total = stats['wins'] + stats['losses']
            if total > 0:
                confidence_analysis[range_key] = {
                    'success_rate': (stats['wins'] / total * 100),
                    'wins': stats['wins'],
                    'losses': stats['losses'],
                    'total_trades': total,
                    'total_pnl': stats['total_pnl'],
                    'average_pnl': stats['total_pnl'] / total
                }

        # Save insight
        if confidence_analysis:
            best_range = max(confidence_analysis.items(), key=lambda x: x[1]['success_rate'])
            self.db.save_learning_insight(
                'CONFIDENCE_ANALYSIS',
                {
                    'best_confidence_range': best_range[0],
                    'success_rate': best_range[1]['success_rate'],
                    'sample_size': sum(a['total_trades'] for a in confidence_analysis.values()),
                    'recommendation': f"Focus on trades with confidence in {best_range[0]} range",
                    'data': confidence_analysis
                }
            )

        logger.info(f"Confidence analysis complete")
        return confidence_analysis

    def analyze_market_conditions(self) -> Dict:
        """Analyze which market conditions lead to best results"""
        logger.info("Analyzing market condition performance...")

        trades = self.db.get_trade_history(status='CLOSED', limit=1000)

        if not trades:
            return {}

        market_stats = defaultdict(lambda: {'wins': 0, 'losses': 0, 'total_pnl': 0})

        for trade in trades:
            decision = self._get_decision_for_trade(trade['decision_id'])
            if not decision:
                continue

            market_structure = decision.get('market_structure', 'UNKNOWN')
            order_book_pressure = decision.get('order_book_pressure', 'UNKNOWN')

            condition_key = f"{market_structure}_{order_book_pressure}"

            if trade['winning_trade']:
                market_stats[condition_key]['wins'] += 1
            else:
                market_stats[condition_key]['losses'] += 1

            market_stats[condition_key]['total_pnl'] += trade.get('pnl', 0)

        # Calculate statistics
        market_analysis = {}
        for condition, stats in market_stats.items():
            total = stats['wins'] + stats['losses']
            if total > 0:
                market_analysis[condition] = {
                    'success_rate': (stats['wins'] / total * 100),
                    'wins': stats['wins'],
                    'losses': stats['losses'],
                    'total_trades': total,
                    'total_pnl': stats['total_pnl'],
                    'average_pnl': stats['total_pnl'] / total
                }

        # Save insights
        if market_analysis:
            best_conditions = sorted(market_analysis.items(), key=lambda x: x[1]['success_rate'], reverse=True)[:3]
            worst_conditions = sorted(market_analysis.items(), key=lambda x: x[1]['success_rate'])[:3]

            self.db.save_learning_insight(
                'MARKET_CONDITIONS',
                {
                    'best_conditions': [c[0] for c in best_conditions],
                    'worst_conditions': [c[0] for c in worst_conditions],
                    'sample_size': sum(a['total_trades'] for a in market_analysis.values()),
                    'recommendation': f"Prefer trading in {best_conditions[0][0] if best_conditions else 'N/A'} conditions",
                    'data': market_analysis
                }
            )

        logger.info(f"Market conditions analysis complete")
        return market_analysis

    def get_trade_recommendations(self, current_decision: Dict) -> Dict:
        """
        Get recommendations based on past learnings for a new decision

        Args:
            current_decision: Current AI decision dict

        Returns:
            Dict with recommendations and adjusted confidence
        """
        recommendations = {
            'original_confidence': current_decision['decision']['confidence'],
            'adjusted_confidence': current_decision['decision']['confidence'],
            'adjustments': [],
            'warnings': [],
            'should_trade': True
        }

        # Analyze patterns in current decision
        patterns = current_decision['analysis'].get('patterns_detected', [])

        for pattern in patterns:
            pattern_perf = self.db.analyze_pattern_performance(pattern)

            if pattern_perf.get('sample_size', 0) >= 5:
                success_rate = pattern_perf['success_rate']

                if success_rate > 70:
                    # Good pattern - boost confidence
                    boost = 5
                    recommendations['adjusted_confidence'] = min(100, recommendations['adjusted_confidence'] + boost)
                    recommendations['adjustments'].append(
                        f"Pattern '{pattern}' has {success_rate:.1f}% success rate (+{boost}% confidence)"
                    )
                elif success_rate < 40:
                    # Bad pattern - reduce confidence
                    penalty = 10
                    recommendations['adjusted_confidence'] = max(0, recommendations['adjusted_confidence'] - penalty)
                    recommendations['warnings'].append(
                        f"Pattern '{pattern}' has only {success_rate:.1f}% success rate (-{penalty}% confidence)"
                    )

        # Check market conditions
        market_structure = current_decision['analysis'].get('market_structure')
        order_book_pressure = current_decision['analysis'].get('order_book_pressure')

        if market_structure and order_book_pressure:
            condition_key = f"{market_structure}_{order_book_pressure}"

            # Get historical performance for this condition
            trades = self.db.get_trade_history(limit=100)
            condition_trades = [
                t for t in trades
                if self._get_decision_for_trade(t['decision_id'])
                and self._get_decision_for_trade(t['decision_id']).get('market_structure') == market_structure
                and self._get_decision_for_trade(t['decision_id']).get('order_book_pressure') == order_book_pressure
            ]

            if len(condition_trades) >= 5:
                wins = sum(1 for t in condition_trades if t['winning_trade'])
                success_rate = (wins / len(condition_trades) * 100)

                if success_rate < 40:
                    recommendations['warnings'].append(
                        f"Market condition {condition_key} has low success rate ({success_rate:.1f}%)"
                    )
                    recommendations['adjusted_confidence'] -= 10

        # Final decision
        if recommendations['adjusted_confidence'] < 60:
            recommendations['should_trade'] = False
            recommendations['warnings'].append(
                f"Adjusted confidence ({recommendations['adjusted_confidence']}%) below minimum threshold"
            )

        logger.info(f"Trade recommendations generated: {recommendations['adjusted_confidence']}% confidence (original: {recommendations['original_confidence']}%)")

        return recommendations

    def generate_daily_report(self) -> Dict:
        """Generate daily learning report"""
        logger.info("Generating daily learning report...")

        # Analyze everything
        pattern_analysis = self.analyze_all_patterns()
        confidence_analysis = self.analyze_confidence_levels()
        market_analysis = self.analyze_market_conditions()

        # Get overall stats
        stats = self.db.get_performance_stats()

        report = {
            'timestamp': datetime.now().isoformat(),
            'overall_stats': stats,
            'pattern_analysis': pattern_analysis,
            'confidence_analysis': confidence_analysis,
            'market_analysis': market_analysis,
            'top_recommendations': self._generate_top_recommendations(
                pattern_analysis,
                confidence_analysis,
                market_analysis
            )
        }

        logger.info("Daily report generated")
        return report

    def _generate_top_recommendations(self, pattern_analysis: Dict, confidence_analysis: Dict, market_analysis: Dict) -> List[str]:
        """Generate top 5 actionable recommendations"""
        recommendations = []

        # Best patterns
        if pattern_analysis:
            best_patterns = sorted(pattern_analysis.items(), key=lambda x: x[1]['success_rate'], reverse=True)[:3]
            for pattern, stats in best_patterns:
                if stats['total_trades'] >= 5 and stats['success_rate'] > 60:
                    recommendations.append(
                        f"FOCUS: '{pattern}' pattern has {stats['success_rate']:.1f}% success rate ({stats['wins']}/{stats['total_trades']} trades)"
                    )

        # Worst patterns to avoid
        if pattern_analysis:
            worst_patterns = sorted(pattern_analysis.items(), key=lambda x: x[1]['success_rate'])[:2]
            for pattern, stats in worst_patterns:
                if stats['total_trades'] >= 5 and stats['success_rate'] < 40:
                    recommendations.append(
                        f"AVOID: '{pattern}' pattern has only {stats['success_rate']:.1f}% success rate"
                    )

        # Confidence insights
        if confidence_analysis:
            best_confidence = max(confidence_analysis.items(), key=lambda x: x[1]['success_rate'])
            recommendations.append(
                f"CONFIDENCE: Best results with {best_confidence[0]} confidence ({best_confidence[1]['success_rate']:.1f}% win rate)"
            )

        # Market conditions
        if market_analysis:
            best_market = max(market_analysis.items(), key=lambda x: x[1]['success_rate'])
            recommendations.append(
                f"MARKET: Best performance in {best_market[0]} conditions ({best_market[1]['success_rate']:.1f}% win rate)"
            )

        return recommendations[:5]

    def _get_decision_for_trade(self, decision_id: int) -> Dict:
        """Get decision data for a trade"""
        if not decision_id:
            return None

        decisions = self.db.get_decision_history(limit=10000)
        for decision in decisions:
            if decision['id'] == decision_id:
                return decision

        return None

    def _get_pattern_recommendation(self, success_rate: float, sample_size: int) -> str:
        """Get recommendation for a pattern based on performance"""
        if sample_size < 5:
            return "INSUFFICIENT_DATA"
        elif success_rate >= 70:
            return "HIGHLY_RECOMMENDED"
        elif success_rate >= 55:
            return "RECOMMENDED"
        elif success_rate >= 45:
            return "NEUTRAL"
        elif success_rate >= 30:
            return "CAUTION"
        else:
            return "AVOID"


if __name__ == "__main__":
    # Test learning engine
    logging.basicConfig(level=logging.INFO)

    from core.trading_database import TradingDatabase

    db = TradingDatabase("data/test_trading.db")
    engine = LearningEngine(db)

    # Generate report
    report = engine.generate_daily_report()
    print("\n=== DAILY LEARNING REPORT ===")
    print(json.dumps(report, indent=2))

    db.close()
