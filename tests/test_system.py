"""
Basic system tests
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """Test that all modules can be imported"""
    try:
        from agents import (
            OrchestratorAgent,
            MarketAnalysisAgent,
            RiskManagementAgent,
            ExecutionAgent
        )
        from utils import setup_logger, DatabaseManager
        from monitoring import TradingDashboard

        print("✓ All imports successful")
        return True

    except ImportError as e:
        print(f"✗ Import error: {str(e)}")
        return False


def test_config_loading():
    """Test configuration loading"""
    try:
        import yaml
        from dotenv import load_dotenv

        load_dotenv()

        config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'

        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        assert 'trading' in config
        assert 'risk' in config
        assert 'kucoin' in config

        print("✓ Configuration loading successful")
        return True

    except Exception as e:
        print(f"✗ Configuration error: {str(e)}")
        return False


def test_logger():
    """Test logger setup"""
    try:
        from utils.logger import setup_logger

        logger = setup_logger('test', log_file='logs/test.log')
        logger.info("Test message")
        logger.warning("Test warning")
        logger.error("Test error")

        print("✓ Logger setup successful")
        return True

    except Exception as e:
        print(f"✗ Logger error: {str(e)}")
        return False


def test_database():
    """Test database setup"""
    try:
        from utils.database import DatabaseManager

        config = {
            'type': 'sqlite',
            'name': 'test_trading'
        }

        db = DatabaseManager(config)

        print("✓ Database setup successful")
        return True

    except Exception as e:
        print(f"✗ Database error: {str(e)}")
        return False


def run_tests():
    """Run all tests"""
    print("=" * 60)
    print("  KuCoin Trading System - Basic Tests")
    print("=" * 60)
    print()

    tests = [
        ("Module Imports", test_imports),
        ("Configuration Loading", test_config_loading),
        ("Logger Setup", test_logger),
        ("Database Setup", test_database)
    ]

    results = []

    for test_name, test_func in tests:
        print(f"Running: {test_name}...")
        result = test_func()
        results.append(result)
        print()

    print("=" * 60)
    passed = sum(results)
    total = len(results)

    print(f"Tests Passed: {passed}/{total}")

    if passed == total:
        print("✅ All tests passed!")
    else:
        print("⚠️  Some tests failed")

    print("=" * 60)

    return passed == total


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
