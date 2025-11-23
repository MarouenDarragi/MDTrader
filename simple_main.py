"""
Simple Main Entry Point for KuCoin + Gemini Trading System
Minimal, clean, functional
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv

# Add core directory to path
sys.path.insert(0, str(Path(__file__).parent))

from core.trading_system import SimpleTradingSystem


def setup_logging():
    """Setup logging configuration"""
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/trading.log', encoding='utf-8')
        ]
    )


def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['GEMINI_API_KEY']

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print("\n❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set them in your .env file or environment")
        print("Example .env file:")
        print("""
GEMINI_API_KEY=your_gemini_api_key_here
KUCOIN_API_KEY=your_kucoin_key (optional for public data)
KUCOIN_API_SECRET=your_kucoin_secret (optional for public data)
KUCOIN_API_PASSPHRASE=your_kucoin_passphrase (optional for public data)
INITIAL_CAPITAL=10000
USE_SANDBOX=true
""")
        return False

    return True


def print_welcome():
    """Print welcome message"""
    print("\n" + "="*70)
    print("  KuCoin Spot + Gemini Flash 2.5 Trading System")
    print("  Autonomous Pattern Discovery & Trading")
    print("="*70)
    print(f"\n  Capital: ${os.getenv('INITIAL_CAPITAL', '10000')}")
    print(f"  Mode: {'SANDBOX (Testing)' if os.getenv('USE_SANDBOX', 'true') == 'true' else 'LIVE (Real Money!)'}")
    print(f"  Model: Google Gemini Flash 2.5 (FREE tier)")
    print(f"  Market: KuCoin SPOT only")
    print("\n" + "="*70 + "\n")


async def main():
    """Main entry point"""

    # Load environment variables
    load_dotenv()

    # Setup logging
    setup_logging()

    # Check environment
    if not check_environment():
        sys.exit(1)

    # Print welcome
    print_welcome()

    # Initialize and start trading system
    system = SimpleTradingSystem(config_path='config/simple_config.yaml')

    try:
        # Start the system
        await system.start()

    except KeyboardInterrupt:
        print("\n\nShutdown signal received...")
        await system.shutdown()

    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        logging.exception("Fatal error occurred")
        sys.exit(1)


if __name__ == "__main__":
    try:
        # Run the async main function
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\n\nSystem stopped by user")

    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)
