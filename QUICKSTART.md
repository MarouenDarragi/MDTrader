# ⚡ Quick Start Guide

Get your KuCoin SPOT + Gemini trading system running in 5 minutes!

## Prerequisites Checklist

- [ ] Python 3.10+ installed
- [ ] Google Gemini API key (FREE tier available)
- [ ] KuCoin account (optiffonal for public data, required for trading)

## Setup Steps

### 1. Get Google Gemini API Key (FREE)

1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your key

### 2. Install Dependencies (2 minutes)

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install core packages
pip install -r requirements_core.txt
```

### 3. Configure Credentials (1 minute)

Create a `.env` file:

```env
# REQUIRED - Google Gemini API (FREE tier)
GEMINI_API_KEY=your_gemini_api_key_here

# OPTIONAL - KuCoin API (for trading, not needed for market data viewing)
KUCOIN_API_KEY=your_kucoin_key
KUCOIN_API_SECRET=your_kucoin_secret
KUCOIN_API_PASSPHRASE=your_kucoin_passphrase

# Trading Config
INITIAL_CAPITAL=10000
USE_SANDBOX=true
```

### 4. Run the Dashboard (View Real Market Data)

```bash
streamlit run simple_dashboard.py
```

Open browser to: http://localhost:8501

This will show:
- ✅ Real-time KuCoin market data
- ✅ Candlestick charts
- ✅ Order book visualization
- ✅ Gemini AI analysis (click "Analyze" button)

### 5. Run the Trading System (Optional - for autonomous trading)

```bash
python simple_main.py
```

This will:
- Fetch real market data every 60 seconds
- Analyze with Gemini Flash 2.5
- Make autonomous trading decisions
- Log everything to `logs/trading.log`

**Note:** With `USE_SANDBOX=true`, trades are simulated (no real money)

## Going Live (Real Trading)

⚠️ **Only after testing in sandbox mode for several days!**

1. **Set up KuCoin API keys** with SPOT trading permissions

2. **Add KuCoin credentials** to `.env`:
   ```env
   KUCOIN_API_KEY=your_real_key
   KUCOIN_API_SECRET=your_real_secret
   KUCOIN_API_PASSPHRASE=your_real_passphrase
   USE_SANDBOX=false
   ```

3. **Adjust risk parameters** in `config/simple_config.yaml`:
   ```yaml
   risk:
     max_daily_loss: 0.02  # 2% max daily loss
     max_position_size: 0.05  # 5% per trade (start small!)
     min_confidence: 80  # Require 80% confidence

   trading:
     min_order_size: 10  # Start with $10 minimum
     max_order_size: 100  # Cap at $100 maximum
   ```

4. **Run with real money:**
   ```bash
   python simple_main.py
   ```

## Troubleshooting

### "No Gemini API key" error
- Get key from: https://makersuite.google.com/app/apikey
- Add to `.env`: `GEMINI_API_KEY=your_key_here`

### "Module not found" errors
```bash
pip install -r requirements_core.txt
```

### Dashboard doesn't show data
- Check internet connection
- KuCoin public API doesn't need credentials
- If error persists, check `logs/trading.log`

### No trades executing
- Normal! System is conservative
- Requires 70%+ confidence by default
- Check logs: `logs/trading.log`
- Try lowering `min_confidence` in config

## Quick Commands

```bash
# View market data (dashboard)
streamlit run simple_dashboard.py

# Run autonomous trading
python simple_main.py

# Test KuCoin connection
python -c "from core.kucoin_spot import KuCoinSpotClient; c=KuCoinSpotClient(); print(c.get_ticker('BTC-USDT'))"

# Test Gemini
python -c "from core.gemini_brain import GeminiTradingBrain; b=GeminiTradingBrain(); print('Gemini OK')"

# View logs (Windows)
type logs\trading.log
# View logs (Linux/Mac)
tail -f logs/trading.log
```

## Safety Reminders

⚠️ **Dashboard is safe** - only views data, no trading
⚠️ **Sandbox mode is safe** - no real money used
⚠️ **Start with dashboard first** - understand the data
⚠️ **Test in sandbox for days** - before going live
⚠️ **Start with tiny amounts** - when going live
⚠️ **Never invest more than you can afford to lose**

## What Makes This System Different

✨ **Simple & Clean** - No complex setup, just works
🧠 **AI-Powered** - Gemini Flash 2.5 (FREE tier)
📊 **Real Data** - Direct from KuCoin SPOT market
🎯 **Pattern Discovery** - Finds hidden patterns
💰 **SPOT Only** - No leverage, no futures
🚀 **Autonomous** - Runs 24/7 once configured

## System Features

- ✅ Real-time market data from KuCoin
- ✅ Candlestick charts & order book visualization
- ✅ AI pattern discovery (beyond classic indicators)
- ✅ Autonomous decision making
- ✅ Risk management (stop loss, position sizing)
- ✅ Detailed logging
- ✅ Sandbox testing mode
- ✅ FREE Gemini API tier

## Next Steps

1. **Play with the dashboard** - Get familiar with market data
2. **Try Gemini analysis** - Click "Analyze" button
3. **Read the code** - It's simple and well-commented:
   - `core/kucoin_spot.py` - Market data
   - `core/gemini_brain.py` - AI analysis
   - `core/trading_system.py` - Main trading logic
4. **Customize** - Edit `config/simple_config.yaml`
5. **Test in sandbox** - Run `simple_main.py`

## Support

Need help?
1. Check logs: `logs/trading.log`
2. Review code (it's simple!)
3. Check `.env` configuration
4. Try the test commands above

---

**You're all set!** Start with the dashboard, then progress to autonomous trading 🚀
