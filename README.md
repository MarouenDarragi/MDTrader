# KuCoin Multi-Agent Trading System

An advanced automated trading system powered by Google Vertex AI and KuCoin API, featuring multiple specialized AI agents for market analysis, risk management, and trade execution.

## Features

- **Multi-Agent Architecture**: Specialized agents for orchestration, market analysis, risk management, and execution
- **Advanced Technical Analysis**: 10+ technical indicators including RSI, MACD, Bollinger Bands, EMAs, ATR, and more
- **Intelligent Risk Management**: Kelly Criterion-based position sizing, stop-loss, take-profit, and portfolio monitoring
- **Real-time Monitoring**: Streamlit dashboard for live system monitoring
- **Database Persistence**: PostgreSQL/SQLite support for trade history and metrics
- **Comprehensive Logging**: Detailed logging for all system operations

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Orchestrator Agent                      │
│           (Coordinates all trading decisions)            │
└───────────────┬──────────────────┬─────────────────────┘
                │                  │
    ┌───────────▼──────────┐  ┌────▼───────────────────┐
    │  Market Analysis     │  │  Risk Management       │
    │  Agent               │  │  Agent                 │
    │  • Technical         │  │  • Position Sizing     │
    │    Indicators        │  │  • Risk Assessment     │
    │  • Pattern           │  │  • Portfolio Monitor   │
    │    Recognition       │  │                        │
    └──────────────────────┘  └────────────────────────┘
                │                  │
                └────────┬─────────┘
                         │
                ┌────────▼──────────┐
                │  Execution Agent  │
                │  • Order Mgmt     │
                │  • KuCoin API     │
                │  • Fill Monitor   │
                └───────────────────┘
```

## Prerequisites

- Python 3.10 or higher
- KuCoin account with API credentials
- Google Cloud account with Vertex AI enabled (optional, for advanced AI features)
- PostgreSQL (optional, SQLite fallback available)

## Installation

### 1. Clone or Download the Project

```bash
cd kucoin-trading-system
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install TA-Lib (Optional but Recommended)

**Windows:**
- Download TA-Lib wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib
- Install: `pip install TA_Lib‑0.4.XX‑cpXX‑cpXX‑win_amd64.whl`

**Linux:**
```bash
sudo apt-get install ta-lib
pip install TA-Lib
```

**Mac:**
```bash
brew install ta-lib
pip install TA-Lib
```

### 5. Setup Configuration

#### Create .env file

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# KuCoin API Credentials
KUCOIN_API_KEY=your_api_key_here
KUCOIN_API_SECRET=your_api_secret_here
KUCOIN_API_PASSPHRASE=your_api_passphrase_here

# Database
DB_USER=postgres
DB_PASSWORD=your_password

# Google Cloud (Optional)
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json
```

#### Configure config.yaml

Edit `config/config.yaml` to customize:
- Trading symbols
- Timeframes
- Risk parameters
- Technical indicators

### 6. Setup Database

```bash
python scripts/setup_database.py
```

## Usage

### Start the Trading System

```bash
python main.py
```

The system will:
1. Initialize all agents
2. Connect to KuCoin API
3. Begin monitoring configured trading pairs
4. Execute trades based on signals and risk assessment
5. Log all activities to `logs/trading_system.log`

### Run the Monitoring Dashboard

In a separate terminal:

```bash
python scripts/run_dashboard.py
```

Or directly with Streamlit:

```bash
streamlit run monitoring/dashboard.py
```

Access the dashboard at: http://localhost:8501

### Testing Mode (Sandbox)

To test without real money, enable sandbox mode in `config/config.yaml`:

```yaml
kucoin:
  sandbox: true
  url: "https://openapi-sandbox.kucoin.com"
```

## Configuration

### Trading Settings

```yaml
trading:
  symbols:
    - "BTC-USDT"
    - "ETH-USDT"
    - "SOL-USDT"
  timeframe: "15min"
  interval: 60  # seconds between analysis cycles
  min_trade_size: 10  # USDT
  max_trade_size: 1000  # USDT
```

### Risk Management

```yaml
risk:
  max_daily_loss: 0.02  # 2% maximum daily loss
  max_position_size: 0.1  # 10% of portfolio per trade
  max_drawdown: 0.05  # 5% maximum drawdown
  risk_reward_ratio: 2.0  # Minimum 1:2 risk/reward
  max_open_positions: 5  # Maximum concurrent positions
```

### Technical Indicators

```yaml
indicators:
  rsi:
    period: 14
    overbought: 70
    oversold: 30
  macd:
    fast: 12
    slow: 26
    signal: 9
  bollinger_bands:
    period: 20
    std_dev: 2
```

## System Components

### Agents

#### 1. Orchestrator Agent
- Coordinates all other agents
- Makes final trading decisions
- Manages agent communication

#### 2. Market Analysis Agent
- Calculates technical indicators
- Detects chart patterns
- Analyzes volume
- Identifies support/resistance levels
- Generates trading signals

#### 3. Risk Management Agent
- Calculates optimal position sizes (Kelly Criterion)
- Sets stop-loss and take-profit levels
- Monitors portfolio risk
- Enforces risk limits

#### 4. Execution Agent
- Places orders on KuCoin
- Monitors order fills
- Manages active positions
- Handles order cancellations

### Utilities

- **Logger**: Comprehensive logging system
- **Database Manager**: Trade and metrics persistence
- **Dashboard**: Real-time monitoring interface

## Project Structure

```
kucoin-trading-system/
├── agents/
│   ├── __init__.py
│   ├── orchestrator_agent.py
│   ├── market_analysis_agent.py
│   ├── risk_management_agent.py
│   └── execution_agent.py
├── config/
│   └── config.yaml
├── monitoring/
│   ├── __init__.py
│   └── dashboard.py
├── utils/
│   ├── __init__.py
│   ├── logger.py
│   └── database.py
├── scripts/
│   ├── setup_database.py
│   └── run_dashboard.py
├── logs/
│   └── (log files)
├── data/
│   └── (data files)
├── tests/
│   └── (test files)
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Monitoring & Logs

### Log Files

All system activities are logged to:
- `logs/trading_system.log` - Main system log
- Automatic rotation at 100MB
- Keeps last 10 backup files

### Dashboard Metrics

The Streamlit dashboard displays:
- Portfolio value and performance
- Daily P&L
- Win rate
- Active positions
- Recent trades
- Agent status
- Real-time charts

## Safety Features

1. **Sandbox Mode**: Test strategies without real money
2. **Stop Loss**: Automatic stop-loss on all positions
3. **Position Limits**: Maximum position size and count
4. **Daily Loss Limits**: Automatic trading halt
5. **Risk Assessment**: Every trade evaluated before execution
6. **Order Confirmation**: Double-check before execution

## Troubleshooting

### Common Issues

**TA-Lib Installation Errors**
- System will work without TA-Lib using fallback calculations
- For full functionality, install TA-Lib native library

**Database Connection Errors**
- System will fall back to SQLite if PostgreSQL unavailable
- Check database credentials in .env

**KuCoin API Errors**
- Verify API credentials in .env
- Check API permissions (trading, spot)
- Ensure IP whitelist if configured

**Google Vertex AI Errors**
- Vertex AI is optional for basic functionality
- Check credentials and project configuration
- Ensure Vertex AI API is enabled

### Debug Mode

Enable debug logging in `config/config.yaml`:

```yaml
logging:
  level: "DEBUG"
```

## Performance Optimization

1. **Adjust Trading Interval**: Increase interval for lower API usage
2. **Limit Symbols**: Trade fewer pairs to reduce processing
3. **Optimize Indicators**: Disable unused indicators
4. **Database Cleanup**: Regularly archive old data

## Backtesting

To backtest strategies:

```python
# TODO: Implement backtesting module
from backtesting import Backtest
```

## Security Best Practices

1. **Never commit .env file** to version control
2. **Use read-only API keys** for testing
3. **Enable IP whitelist** on KuCoin API
4. **Rotate API keys** regularly
5. **Monitor logs** for suspicious activity
6. **Start with small amounts** in live mode

## Limitations & Disclaimers

**IMPORTANT DISCLAIMERS:**

⚠️ **This is educational software**. Trading cryptocurrencies involves substantial risk of loss.

⚠️ **No guarantees**: Past performance does not guarantee future results.

⚠️ **Use at your own risk**: The developers are not responsible for any financial losses.

⚠️ **Test thoroughly**: Always test in sandbox mode before using real funds.

⚠️ **Start small**: Begin with minimal amounts to understand system behavior.

## Roadmap

- [ ] Add more trading strategies
- [ ] Implement backtesting framework
- [ ] Support for futures trading
- [ ] Mobile notifications
- [ ] Advanced ML models
- [ ] Multi-exchange support
- [ ] Paper trading mode
- [ ] Strategy marketplace

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues and questions:

1. Check the logs in `logs/trading_system.log`
2. Review configuration in `config/config.yaml`
3. Consult KuCoin API documentation
4. Open an issue on GitHub

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- Google Vertex AI for agent framework
- KuCoin for trading API
- TA-Lib for technical analysis
- Streamlit for dashboard
- The open-source community

## Resources

- [KuCoin API Documentation](https://docs.kucoin.com/)
- [Google Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [TA-Lib Documentation](https://ta-lib.github.io/ta-lib-python/)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

**Happy Trading!** Remember to always practice responsible trading and never invest more than you can afford to lose.
