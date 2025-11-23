# 🚀 نظام التداول الآلي المتطور - KuCoin Multi-Agent Trading System
## باستخدام Google Vertex AI ADK و KuCoin API

---

## 📋 جدول المحتويات

1. [نظرة عامة على المشروع](#نظرة-عامة)
2. [البنية التقنية](#البنية-التقنية)
3. [المتطلبات والإعدادات](#المتطلبات)
4. [تصميم نظام Multi-Agent](#تصميم-النظام)
5. [التنفيذ التقني](#التنفيذ)
6. [واجهة المراقبة](#الواجهة)
7. [الأمان والمخاطر](#الأمان)

---

## 🎯 نظرة عامة على المشروع {#نظرة-عامة}

### الهدف الرئيسي
بناء نظام تداول آلي احترافي يعمل كشركة تداول متكاملة، مع وكلاء ذكيين قادرين على:
- التحليل الفني والأساسي المتقدم
- اتخاذ القرارات الآلية بناءً على ظروف السوق
- التكيف والتعلم من الأداء السابق
- استغلال الموجات الصعودية قصيرة المدى (Scalping)

### المواصفات الأساسية
- **المنصة**: KuCoin Spot Trading
- **التقنية الأساسية**: Google Vertex AI ADK Multi-Agent System
- **لغة البرمجة**: Python 3.10+
- **البيئة**: Local Development (مع إمكانية النشر لاحقاً)

---

## 🏗️ البنية التقنية {#البنية-التقنية}

### المكونات الرئيسية

```mermaid
graph TD
    A[Orchestrator Agent] --> B[Market Analysis Agent]
    A --> C[Risk Management Agent]
    A --> D[Execution Agent]
    B --> E[Technical Indicators Agent]
    B --> F[Sentiment Analysis Agent]
    C --> G[Portfolio Manager Agent]
    D --> H[KuCoin API Interface]
    
    I[Data Pipeline] --> B
    J[Historical Data Storage] --> B
    K[Real-time Feed] --> B
    L[Monitoring Dashboard] --> A
```

### التقنيات المستخدمة

| المكون | التقنية | الغرض |
|--------|---------|-------|
| **Multi-Agent Framework** | Google Vertex AI ADK | إطار العمل الأساسي للوكلاء |
| **LLM Model** | Gemini 2.5 Pro | معالجة اللغة الطبيعية والتحليل |
| **Trading API** | KuCoin Python SDK | تنفيذ الأوامر والحصول على البيانات |
| **Technical Analysis** | TA-Lib, pandas-ta | المؤشرات الفنية |
| **Backtesting** | Backtesting.py | اختبار الاستراتيجيات |
| **Database** | PostgreSQL + TimescaleDB | تخزين البيانات التاريخية |
| **Monitoring** | Streamlit + Plotly | واجهة المراقبة |
| **Message Queue** | Redis | التواصل بين الوكلاء |

---

## 📦 المتطلبات والإعدادات {#المتطلبات}

### 1. متطلبات النظام

```bash
# متطلبات الأجهزة الموصى بها
- CPU: 8 cores أو أكثر
- RAM: 16GB minimum
- Storage: 100GB SSD
- Internet: Stable connection with low latency
```

### 2. إعداد البيئة

```bash
# إنشاء بيئة Python افتراضية
python3.10 -m venv trading_env
source trading_env/bin/activate  # Linux/Mac
# أو
trading_env\Scripts\activate  # Windows

# تثبيت المكتبات الأساسية
pip install --upgrade pip
```

### 3. المكتبات المطلوبة

```python
# requirements.txt
# Google Vertex AI & ADK
google-cloud-aiplatform>=1.112.0
vertexai>=1.0.0
google-auth>=2.20.0

# KuCoin API
kucoin-python>=1.0.11
python-kucoin>=2.2.0

# Technical Analysis
TA-Lib>=0.4.32
pandas-ta>=0.3.14b
numpy>=1.24.0
pandas>=2.0.0

# Backtesting & Strategy
backtesting>=0.6.5
bt>=0.2.10

# Database
psycopg2-binary>=2.9.9
sqlalchemy>=2.0.0
timescale>=1.0.0

# Monitoring & Visualization
streamlit>=1.28.0
plotly>=5.18.0
dash>=2.14.0

# Utilities
python-dotenv>=1.0.0
pyyaml>=6.0
redis>=5.0.0
celery>=5.3.0
websocket-client>=1.6.0
ccxt>=4.0.0  # للمقارنة مع منصات أخرى

# AI & ML
openai>=1.0.0  # للتحليل المتقدم
scikit-learn>=1.3.0
tensorflow>=2.15.0  # للتنبؤات المتقدمة
```

### 4. إعداد Google Cloud

```bash
# تثبيت Google Cloud SDK
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# تسجيل الدخول وإعداد المشروع
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# تفعيل الخدمات المطلوبة
gcloud services enable aiplatform.googleapis.com
gcloud services enable compute.googleapis.com
gcloud services enable storage-component.googleapis.com

# إعداد المصادقة
gcloud auth application-default login
```

### 5. إعداد KuCoin API

```python
# config/kucoin_config.py
import os
from dotenv import load_dotenv

load_dotenv()

KUCOIN_CONFIG = {
    'api_key': os.getenv('KUCOIN_API_KEY'),
    'api_secret': os.getenv('KUCOIN_API_SECRET'),
    'api_passphrase': os.getenv('KUCOIN_API_PASSPHRASE'),
    'sandbox': False,  # استخدم True للاختبار
    'url': 'https://api.kucoin.com'
}

# إعدادات التداول
TRADING_CONFIG = {
    'base_currency': 'USDT',
    'min_order_size': 10,  # USDT
    'max_order_size': 1000,  # USDT
    'fee_rate': 0.001,  # 0.1%
    'slippage_tolerance': 0.002,  # 0.2%
}
```

---

## 🤖 تصميم نظام Multi-Agent {#تصميم-النظام}

### 1. Orchestrator Agent (الوكيل المنسق)

```python
# agents/orchestrator_agent.py
from google.cloud.aiplatform import agent_engines
from vertexai.preview.reasoning_engines import A2aAgent
from typing import Dict, List, Any
import asyncio

class OrchestratorAgent:
    """
    الوكيل الرئيسي المسؤول عن تنسيق جميع الوكلاء الآخرين
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.model = "gemini-2.5-pro"
        self.agents_registry = {}
        self.initialize_adk()
        
    def initialize_adk(self):
        """إعداد ADK Framework"""
        from vertexai import agent_engines
        
        # تعريف الوكيل باستخدام ADK
        def runnable_builder(**kwargs):
            from autogen import agentchat
            return agentchat.ReasoningAgent(
                name="TradingOrchestrator",
                system_message="""
                You are the master orchestrator of a professional trading firm.
                Your responsibilities:
                1. Coordinate between different specialized agents
                2. Make final trading decisions based on collective analysis
                3. Monitor overall system performance
                4. Adapt strategies based on market conditions
                5. Ensure risk management protocols are followed
                
                Trading Style: High-frequency scalping with focus on small profitable trades
                Risk Tolerance: Conservative with strict stop-losses
                """,
                **kwargs
            )
        
        self.agent = agent_engines.AG2Agent(
            model=self.model,
            runnable_name="orchestrator",
            runnable_builder=runnable_builder,
            llm_config={
                "config_list": [{
                    "project_id": self.config['project_id'],
                    "location": self.config['location'],
                    "model": self.model,
                    "api_type": "google",
                }]
            }
        )
    
    async def coordinate_trading_decision(self, market_data: Dict) -> Dict:
        """
        تنسيق قرار التداول بين جميع الوكلاء
        """
        tasks = []
        
        # جمع التحليلات من الوكلاء المختلفين
        tasks.append(self.get_technical_analysis(market_data))
        tasks.append(self.get_sentiment_analysis(market_data))
        tasks.append(self.get_risk_assessment(market_data))
        
        analyses = await asyncio.gather(*tasks)
        
        # اتخاذ القرار النهائي
        decision = await self.make_final_decision(analyses)
        
        return decision
    
    async def get_technical_analysis(self, data: Dict) -> Dict:
        """الحصول على التحليل الفني"""
        return await self.agents_registry['technical'].analyze(data)
    
    async def get_sentiment_analysis(self, data: Dict) -> Dict:
        """الحصول على تحليل المشاعر"""
        return await self.agents_registry['sentiment'].analyze(data)
    
    async def get_risk_assessment(self, data: Dict) -> Dict:
        """تقييم المخاطر"""
        return await self.agents_registry['risk'].assess(data)
    
    async def make_final_decision(self, analyses: List[Dict]) -> Dict:
        """
        اتخاذ القرار النهائي بناءً على جميع التحليلات
        """
        prompt = f"""
        Based on the following analyses, make a trading decision:
        
        Technical Analysis: {analyses[0]}
        Sentiment Analysis: {analyses[1]}
        Risk Assessment: {analyses[2]}
        
        Decision criteria:
        - Only enter trades with >60% confidence
        - Ensure profit after fees (0.1% each side)
        - Maximum risk per trade: 1% of portfolio
        
        Return a JSON decision with:
        - action: BUY/SELL/HOLD
        - confidence: 0-100
        - size: position size in USDT
        - entry_price: suggested entry
        - stop_loss: stop loss price
        - take_profit: take profit price
        - reasoning: brief explanation
        """
        
        response = await self.agent.query(prompt)
        return response
```

### 2. Market Analysis Agent (وكيل تحليل السوق)

```python
# agents/market_analysis_agent.py
import talib
import pandas as pd
import numpy as np
from typing import Dict, List
from kucoin.client import Market

class MarketAnalysisAgent:
    """
    وكيل متخصص في التحليل الفني والتعرف على الأنماط
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.market_client = Market(url=config['kucoin_url'])
        self.indicators_config = self.load_indicators_config()
        
    def load_indicators_config(self) -> Dict:
        """تحميل إعدادات المؤشرات الفنية"""
        return {
            'rsi': {'period': 14, 'overbought': 70, 'oversold': 30},
            'macd': {'fast': 12, 'slow': 26, 'signal': 9},
            'bb': {'period': 20, 'std': 2},
            'ema': {'periods': [9, 21, 50, 200]},
            'volume': {'ma_period': 20},
            'atr': {'period': 14},
            'stoch': {'fastk': 14, 'slowk': 3, 'slowd': 3}
        }
    
    async def analyze(self, symbol: str, timeframe: str = '15min') -> Dict:
        """
        تحليل شامل للسوق
        """
        # جلب البيانات التاريخية
        klines = await self.fetch_klines(symbol, timeframe)
        df = self.prepare_dataframe(klines)
        
        # حساب المؤشرات
        indicators = self.calculate_indicators(df)
        
        # تحديد الأنماط
        patterns = self.detect_patterns(df)
        
        # تحليل حجم التداول
        volume_analysis = self.analyze_volume(df)
        
        # تحديد مستويات الدعم والمقاومة
        levels = self.find_support_resistance(df)
        
        # توليد الإشارات
        signals = self.generate_signals(indicators, patterns, volume_analysis)
        
        return {
            'symbol': symbol,
            'timeframe': timeframe,
            'current_price': df['close'].iloc[-1],
            'indicators': indicators,
            'patterns': patterns,
            'volume_analysis': volume_analysis,
            'support_resistance': levels,
            'signals': signals,
            'recommendation': self.get_recommendation(signals)
        }
    
    async def fetch_klines(self, symbol: str, timeframe: str) -> List:
        """جلب الشموع اليابانية"""
        return self.market_client.get_kline(symbol, timeframe)
    
    def prepare_dataframe(self, klines: List) -> pd.DataFrame:
        """تحضير DataFrame للتحليل"""
        df = pd.DataFrame(klines)
        df.columns = ['time', 'open', 'close', 'high', 'low', 'volume', 'amount']
        
        # تحويل الأنواع
        for col in ['open', 'close', 'high', 'low', 'volume']:
            df[col] = df[col].astype(float)
        
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        return df
    
    def calculate_indicators(self, df: pd.DataFrame) -> Dict:
        """حساب جميع المؤشرات الفنية"""
        indicators = {}
        
        # RSI
        indicators['rsi'] = talib.RSI(df['close'], 
                                      timeperiod=self.indicators_config['rsi']['period'])
        
        # MACD
        macd, signal, hist = talib.MACD(
            df['close'],
            fastperiod=self.indicators_config['macd']['fast'],
            slowperiod=self.indicators_config['macd']['slow'],
            signalperiod=self.indicators_config['macd']['signal']
        )
        indicators['macd'] = {'macd': macd, 'signal': signal, 'histogram': hist}
        
        # Bollinger Bands
        upper, middle, lower = talib.BBANDS(
            df['close'],
            timeperiod=self.indicators_config['bb']['period'],
            nbdevup=self.indicators_config['bb']['std'],
            nbdevdn=self.indicators_config['bb']['std']
        )
        indicators['bb'] = {'upper': upper, 'middle': middle, 'lower': lower}
        
        # EMAs
        indicators['ema'] = {}
        for period in self.indicators_config['ema']['periods']:
            indicators['ema'][f'ema{period}'] = talib.EMA(df['close'], timeperiod=period)
        
        # ATR (للتقلب)
        indicators['atr'] = talib.ATR(
            df['high'], df['low'], df['close'],
            timeperiod=self.indicators_config['atr']['period']
        )
        
        # Stochastic
        slowk, slowd = talib.STOCH(
            df['high'], df['low'], df['close'],
            fastk_period=self.indicators_config['stoch']['fastk'],
            slowk_period=self.indicators_config['stoch']['slowk'],
            slowd_period=self.indicators_config['stoch']['slowd']
        )
        indicators['stoch'] = {'slowk': slowk, 'slowd': slowd}
        
        # Volume indicators
        indicators['obv'] = talib.OBV(df['close'], df['volume'])
        indicators['adx'] = talib.ADX(df['high'], df['low'], df['close'])
        
        return indicators
    
    def detect_patterns(self, df: pd.DataFrame) -> Dict:
        """تحديد الأنماط السعرية"""
        patterns = {}
        
        # Candlestick patterns
        patterns['hammer'] = talib.CDLHAMMER(df['open'], df['high'], df['low'], df['close'])
        patterns['doji'] = talib.CDLDOJI(df['open'], df['high'], df['low'], df['close'])
        patterns['engulfing'] = talib.CDLENGULFING(df['open'], df['high'], df['low'], df['close'])
        patterns['morning_star'] = talib.CDLMORNINGSTAR(df['open'], df['high'], df['low'], df['close'])
        patterns['three_white_soldiers'] = talib.CDL3WHITESOLDIERS(df['open'], df['high'], df['low'], df['close'])
        
        # Chart patterns (مبسطة)
        patterns['trend'] = self.detect_trend(df)
        patterns['breakout'] = self.detect_breakout(df)
        
        return patterns
    
    def detect_trend(self, df: pd.DataFrame) -> str:
        """تحديد الاتجاه العام"""
        ema_short = talib.EMA(df['close'], timeperiod=20)
        ema_long = talib.EMA(df['close'], timeperiod=50)
        
        if ema_short.iloc[-1] > ema_long.iloc[-1]:
            return "UPTREND"
        elif ema_short.iloc[-1] < ema_long.iloc[-1]:
            return "DOWNTREND"
        else:
            return "SIDEWAYS"
    
    def detect_breakout(self, df: pd.DataFrame, lookback: int = 20) -> Dict:
        """تحديد الاختراقات"""
        high_20 = df['high'].rolling(window=lookback).max()
        low_20 = df['low'].rolling(window=lookback).min()
        
        current_price = df['close'].iloc[-1]
        
        return {
            'resistance_breakout': current_price > high_20.iloc[-2],
            'support_breakdown': current_price < low_20.iloc[-2],
            'resistance_level': high_20.iloc[-1],
            'support_level': low_20.iloc[-1]
        }
    
    def analyze_volume(self, df: pd.DataFrame) -> Dict:
        """تحليل حجم التداول"""
        volume_ma = df['volume'].rolling(window=20).mean()
        current_volume = df['volume'].iloc[-1]
        
        return {
            'current': current_volume,
            'average': volume_ma.iloc[-1],
            'ratio': current_volume / volume_ma.iloc[-1] if volume_ma.iloc[-1] > 0 else 0,
            'increasing': current_volume > volume_ma.iloc[-1],
            'volume_trend': 'HIGH' if current_volume > 1.5 * volume_ma.iloc[-1] else 'NORMAL'
        }
    
    def find_support_resistance(self, df: pd.DataFrame, window: int = 20) -> Dict:
        """تحديد مستويات الدعم والمقاومة"""
        # استخدام Pivot Points
        pivot = (df['high'] + df['low'] + df['close']) / 3
        
        resistance1 = 2 * pivot - df['low']
        resistance2 = pivot + (df['high'] - df['low'])
        support1 = 2 * pivot - df['high']
        support2 = pivot - (df['high'] - df['low'])
        
        return {
            'pivot': pivot.iloc[-1],
            'resistance': [resistance1.iloc[-1], resistance2.iloc[-1]],
            'support': [support1.iloc[-1], support2.iloc[-1]]
        }
    
    def generate_signals(self, indicators: Dict, patterns: Dict, volume: Dict) -> Dict:
        """توليد إشارات التداول"""
        signals = {
            'buy': [],
            'sell': [],
            'strength': 0
        }
        
        # RSI signals
        rsi_current = indicators['rsi'].iloc[-1] if len(indicators['rsi']) > 0 else 50
        if rsi_current < 30:
            signals['buy'].append({'indicator': 'RSI', 'value': rsi_current, 'weight': 0.2})
        elif rsi_current > 70:
            signals['sell'].append({'indicator': 'RSI', 'value': rsi_current, 'weight': 0.2})
        
        # MACD signals
        macd_hist = indicators['macd']['histogram']
        if len(macd_hist) > 1:
            if macd_hist.iloc[-1] > 0 and macd_hist.iloc[-2] <= 0:
                signals['buy'].append({'indicator': 'MACD', 'value': 'Crossover', 'weight': 0.3})
            elif macd_hist.iloc[-1] < 0 and macd_hist.iloc[-2] >= 0:
                signals['sell'].append({'indicator': 'MACD', 'value': 'Crossunder', 'weight': 0.3})
        
        # Bollinger Bands signals
        bb = indicators['bb']
        current_price = bb['middle'].iloc[-1]
        if current_price <= bb['lower'].iloc[-1]:
            signals['buy'].append({'indicator': 'BB', 'value': 'Touch Lower', 'weight': 0.2})
        elif current_price >= bb['upper'].iloc[-1]:
            signals['sell'].append({'indicator': 'BB', 'value': 'Touch Upper', 'weight': 0.2})
        
        # Pattern signals
        if patterns['trend'] == 'UPTREND':
            signals['buy'].append({'indicator': 'Trend', 'value': 'Uptrend', 'weight': 0.15})
        elif patterns['trend'] == 'DOWNTREND':
            signals['sell'].append({'indicator': 'Trend', 'value': 'Downtrend', 'weight': 0.15})
        
        # Volume confirmation
        if volume['increasing']:
            weight_boost = 0.1
            if signals['buy']:
                for signal in signals['buy']:
                    signal['weight'] += weight_boost
            if signals['sell']:
                for signal in signals['sell']:
                    signal['weight'] += weight_boost
        
        # Calculate overall signal strength
        buy_strength = sum([s['weight'] for s in signals['buy']])
        sell_strength = sum([s['weight'] for s in signals['sell']])
        
        signals['strength'] = buy_strength - sell_strength
        signals['confidence'] = abs(signals['strength']) * 100
        
        return signals
    
    def get_recommendation(self, signals: Dict) -> str:
        """الحصول على التوصية النهائية"""
        if signals['strength'] > 0.5:
            return "STRONG_BUY"
        elif signals['strength'] > 0.2:
            return "BUY"
        elif signals['strength'] < -0.5:
            return "STRONG_SELL"
        elif signals['strength'] < -0.2:
            return "SELL"
        else:
            return "HOLD"
```

### 3. Risk Management Agent (وكيل إدارة المخاطر)

```python
# agents/risk_management_agent.py
import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass
import asyncio

@dataclass
class RiskProfile:
    """ملف المخاطر للمحفظة"""
    max_position_size: float = 0.1  # 10% من المحفظة
    max_daily_loss: float = 0.02  # 2% خسارة يومية
    max_drawdown: float = 0.05  # 5% أقصى انخفاض
    risk_reward_ratio: float = 2.0  # نسبة المخاطرة للربح 1:2
    max_open_positions: int = 5
    correlation_threshold: float = 0.7

class RiskManagementAgent:
    """
    وكيل إدارة المخاطر والمحفظة
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.risk_profile = RiskProfile()
        self.portfolio_state = {}
        self.daily_pnl = 0
        self.open_positions = []
        
    async def assess(self, trade_proposal: Dict) -> Dict:
        """
        تقييم مخاطر صفقة مقترحة
        """
        assessment = {
            'approved': False,
            'position_size': 0,
            'stop_loss': 0,
            'take_profit': 0,
            'risk_score': 0,
            'reasons': []
        }
        
        # التحقق من الحدود اليومية
        if not self.check_daily_limits():
            assessment['reasons'].append("Daily loss limit reached")
            return assessment
        
        # التحقق من عدد المراكز المفتوحة
        if len(self.open_positions) >= self.risk_profile.max_open_positions:
            assessment['reasons'].append("Maximum open positions reached")
            return assessment
        
        # حساب حجم المركز الأمثل
        position_size = self.calculate_position_size(trade_proposal)
        
        # حساب مستويات وقف الخسارة وجني الأرباح
        stop_loss, take_profit = self.calculate_risk_levels(trade_proposal)
        
        # التحقق من نسبة المخاطرة للربح
        risk_reward = self.calculate_risk_reward_ratio(
            trade_proposal['entry_price'],
            stop_loss,
            take_profit
        )
        
        if risk_reward < self.risk_profile.risk_reward_ratio:
            assessment['reasons'].append(f"Risk/Reward ratio too low: {risk_reward:.2f}")
            return assessment
        
        # التحقق من الارتباط مع المراكز الحالية
        correlation_risk = await self.check_correlation_risk(trade_proposal)
        if correlation_risk > self.risk_profile.correlation_threshold:
            assessment['reasons'].append("High correlation with existing positions")
            return assessment
        
        # حساب نقاط المخاطر الإجمالية
        risk_score = self.calculate_risk_score(
            position_size,
            risk_reward,
            correlation_risk,
            trade_proposal.get('confidence', 50)
        )
        
        # الموافقة النهائية
        if risk_score < 70:  # عتبة المخاطر المقبولة
            assessment['approved'] = True
            assessment['position_size'] = position_size
            assessment['stop_loss'] = stop_loss
            assessment['take_profit'] = take_profit
            assessment['risk_score'] = risk_score
            assessment['reasons'].append("Risk assessment passed")
        else:
            assessment['reasons'].append(f"Risk score too high: {risk_score:.0f}")
        
        return assessment
    
    def check_daily_limits(self) -> bool:
        """التحقق من حدود الخسارة اليومية"""
        return abs(self.daily_pnl) < self.risk_profile.max_daily_loss * self.get_portfolio_value()
    
    def calculate_position_size(self, trade: Dict) -> float:
        """
        حساب حجم المركز باستخدام Kelly Criterion مع تعديلات محافظة
        """
        portfolio_value = self.get_portfolio_value()
        confidence = trade.get('confidence', 50) / 100
        
        # Kelly Criterion مبسط
        win_rate = confidence
        avg_win = 0.015  # متوسط الربح المتوقع 1.5%
        avg_loss = 0.005  # متوسط الخسارة المتوقعة 0.5%
        
        kelly_fraction = (win_rate * avg_win - (1 - win_rate) * avg_loss) / avg_win
        kelly_fraction = max(0, min(kelly_fraction, 0.25))  # حد أقصى 25%
        
        # تطبيق عامل الأمان
        safety_factor = 0.4  # استخدام 40% من Kelly
        position_fraction = kelly_fraction * safety_factor
        
        # التحقق من الحد الأقصى للمركز
        position_fraction = min(position_fraction, self.risk_profile.max_position_size)
        
        # حساب القيمة بالدولار
        position_size = portfolio_value * position_fraction
        
        # التحقق من الحد الأدنى للصفقة
        min_trade_size = self.config.get('min_trade_size', 10)
        if position_size < min_trade_size:
            return 0
        
        return round(position_size, 2)
    
    def calculate_risk_levels(self, trade: Dict) -> tuple:
        """
        حساب مستويات وقف الخسارة وجني الأرباح
        """
        entry_price = trade['entry_price']
        atr = trade.get('atr', entry_price * 0.02)  # افتراض 2% إذا لم يتوفر ATR
        
        # Stop Loss: 1.5 ATR
        stop_loss_distance = atr * 1.5
        
        # Take Profit: 3 ATR (نسبة 1:2)
        take_profit_distance = atr * 3
        
        if trade['action'] == 'BUY':
            stop_loss = entry_price - stop_loss_distance
            take_profit = entry_price + take_profit_distance
        else:  # SELL
            stop_loss = entry_price + stop_loss_distance
            take_profit = entry_price - take_profit_distance
        
        return round(stop_loss, 8), round(take_profit, 8)
    
    def calculate_risk_reward_ratio(self, entry: float, stop: float, target: float) -> float:
        """حساب نسبة المخاطرة للربح"""
        risk = abs(entry - stop)
        reward = abs(target - entry)
        
        if risk == 0:
            return 0
        
        return reward / risk
    
    async def check_correlation_risk(self, trade: Dict) -> float:
        """
        التحقق من مخاطر الارتباط مع المراكز المفتوحة
        """
        if not self.open_positions:
            return 0
        
        # حساب الارتباط (مبسط)
        symbol = trade['symbol']
        base_currency = symbol.split('-')[0]
        
        correlation_sum = 0
        for position in self.open_positions:
            if base_currency in position['symbol']:
                correlation_sum += 0.8  # ارتباط عالي
            elif position['symbol'].split('-')[1] == symbol.split('-')[1]:
                correlation_sum += 0.3  # ارتباط متوسط
        
        return min(correlation_sum / len(self.open_positions), 1.0)
    
    def calculate_risk_score(self, position_size: float, risk_reward: float, 
                           correlation: float, confidence: float) -> float:
        """
        حساب نقاط المخاطر الإجمالية (0-100، أقل أفضل)
        """
        # وزن كل عامل
        weights = {
            'position': 0.25,
            'risk_reward': 0.25,
            'correlation': 0.25,
            'confidence': 0.25
        }
        
        # تطبيع القيم
        position_risk = (position_size / self.get_portfolio_value()) * 100
        rr_score = max(0, 100 - (risk_reward * 20))  # كلما زادت النسبة قلت المخاطر
        correlation_score = correlation * 100
        confidence_score = 100 - confidence
        
        # حساب النقاط الإجمالية
        risk_score = (
            position_risk * weights['position'] +
            rr_score * weights['risk_reward'] +
            correlation_score * weights['correlation'] +
            confidence_score * weights['confidence']
        )
        
        return risk_score
    
    def get_portfolio_value(self) -> float:
        """الحصول على قيمة المحفظة الحالية"""
        # هذا يجب أن يتصل بـ KuCoin API للحصول على الرصيد الفعلي
        return self.portfolio_state.get('total_value', 10000)  # افتراضي 10,000 USDT
    
    def update_portfolio_state(self, trade_result: Dict):
        """تحديث حالة المحفظة بعد التداول"""
        if trade_result['status'] == 'filled':
            self.open_positions.append({
                'symbol': trade_result['symbol'],
                'side': trade_result['side'],
                'size': trade_result['size'],
                'entry_price': trade_result['price'],
                'timestamp': trade_result['timestamp']
            })
            
            # تحديث PnL
            if 'pnl' in trade_result:
                self.daily_pnl += trade_result['pnl']
    
    def get_risk_metrics(self) -> Dict:
        """الحصول على مقاييس المخاطر الحالية"""
        portfolio_value = self.get_portfolio_value()
        
        return {
            'portfolio_value': portfolio_value,
            'daily_pnl': self.daily_pnl,
            'daily_pnl_percentage': (self.daily_pnl / portfolio_value) * 100,
            'open_positions': len(self.open_positions),
            'max_positions': self.risk_profile.max_open_positions,
            'risk_utilization': (len(self.open_positions) / self.risk_profile.max_open_positions) * 100
        }
```

### 4. Execution Agent (وكيل التنفيذ)

```python
# agents/execution_agent.py
from kucoin.client import Trade, User
from typing import Dict, Optional, List
import asyncio
import time
from datetime import datetime
import logging

class ExecutionAgent:
    """
    وكيل تنفيذ الأوامر والتعامل مع KuCoin API
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.trade_client = Trade(
            key=config['api_key'],
            secret=config['api_secret'],
            passphrase=config['api_passphrase'],
            url=config['url']
        )
        self.user_client = User(
            config['api_key'],
            config['api_secret'],
            config['api_passphrase']
        )
        self.logger = logging.getLogger(__name__)
        self.active_orders = {}
        
    async def execute_trade(self, trade_decision: Dict) -> Dict:
        """
        تنفيذ قرار التداول
        """
        try:
            # التحقق من الرصيد المتاح
            if not await self.check_balance(trade_decision):
                return {'status': 'failed', 'reason': 'Insufficient balance'}
            
            # تحديد نوع الأمر
            order_type = self.determine_order_type(trade_decision)
            
            # إنشاء وتنفيذ الأمر
            if order_type == 'market':
                result = await self.place_market_order(trade_decision)
            else:
                result = await self.place_limit_order(trade_decision)
            
            # إعداد أوامر وقف الخسارة وجني الأرباح
            if result['status'] == 'filled':
                await self.setup_risk_orders(result, trade_decision)
            
            # تسجيل التداول
            self.log_trade(result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Execution error: {str(e)}")
            return {'status': 'failed', 'reason': str(e)}
    
    async def check_balance(self, trade: Dict) -> bool:
        """التحقق من توفر الرصيد الكافي"""
        accounts = self.user_client.get_account_list()
        
        if trade['action'] == 'BUY':
            # التحقق من رصيد USDT
            required_currency = trade['symbol'].split('-')[1]
            required_amount = trade['size']
        else:  # SELL
            # التحقق من رصيد العملة المراد بيعها
            required_currency = trade['symbol'].split('-')[0]
            required_amount = trade['size'] / trade['entry_price']
        
        for account in accounts:
            if account['currency'] == required_currency and account['type'] == 'trade':
                available = float(account['available'])
                return available >= required_amount * 1.01  # إضافة 1% للرسوم
        
        return False
    
    def determine_order_type(self, trade: Dict) -> str:
        """تحديد نوع الأمر المناسب"""
        # استخدام Market Order للتنفيذ الفوري في حالة الإشارات القوية
        if trade.get('confidence', 0) > 80:
            return 'market'
        
        # استخدام Limit Order للحصول على سعر أفضل
        return 'limit'
    
    async def place_market_order(self, trade: Dict) -> Dict:
        """تنفيذ أمر سوق"""
        try:
            if trade['action'] == 'BUY':
                order_id = self.trade_client.create_market_order(
                    symbol=trade['symbol'],
                    side='buy',
                    size=str(trade['size'])
                )
            else:  # SELL
                # حساب الكمية بالعملة الأساسية
                quantity = trade['size'] / trade['entry_price']
                order_id = self.trade_client.create_market_order(
                    symbol=trade['symbol'],
                    side='sell',
                    size=str(quantity)
                )
            
            # انتظار تنفيذ الأمر
            order_details = await self.wait_for_order_fill(order_id['orderId'])
            
            return {
                'status': 'filled',
                'order_id': order_id['orderId'],
                'symbol': trade['symbol'],
                'side': trade['action'].lower(),
                'size': trade['size'],
                'price': order_details['dealFunds'] / order_details['dealSize'],
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'status': 'failed', 'reason': str(e)}
    
    async def place_limit_order(self, trade: Dict) -> Dict:
        """تنفيذ أمر محدد"""
        try:
            # تحسين السعر قليلاً للحصول على تنفيذ أسرع
            if trade['action'] == 'BUY':
                limit_price = trade['entry_price'] * 1.0005  # إضافة 0.05%
                order_id = self.trade_client.create_limit_order(
                    symbol=trade['symbol'],
                    side='buy',
                    size=str(trade['size'] / limit_price),
                    price=str(limit_price)
                )
            else:  # SELL
                limit_price = trade['entry_price'] * 0.9995  # خصم 0.05%
                quantity = trade['size'] / limit_price
                order_id = self.trade_client.create_limit_order(
                    symbol=trade['symbol'],
                    side='sell',
                    size=str(quantity),
                    price=str(limit_price)
                )
            
            # انتظار التنفيذ مع timeout
            order_details = await self.wait_for_order_fill(
                order_id['orderId'],
                timeout=30
            )
            
            if order_details['isActive']:
                # إلغاء الأمر إذا لم ينفذ
                self.trade_client.cancel_order(order_id['orderId'])
                return {'status': 'cancelled', 'reason': 'Timeout'}
            
            return {
                'status': 'filled',
                'order_id': order_id['orderId'],
                'symbol': trade['symbol'],
                'side': trade['action'].lower(),
                'size': trade['size'],
                'price': float(order_details['price']),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'status': 'failed', 'reason': str(e)}
    
    async def wait_for_order_fill(self, order_id: str, timeout: int = 60) -> Dict:
        """انتظار تنفيذ الأمر"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            order = self.trade_client.get_order_details(order_id)
            
            if not order['isActive']:  # الأمر تم تنفيذه
                return order
            
            await asyncio.sleep(0.5)
        
        return self.trade_client.get_order_details(order_id)
    
    async def setup_risk_orders(self, filled_order: Dict, trade_decision: Dict):
        """إعداد أوامر وقف الخسارة وجني الأرباح"""
        symbol = filled_order['symbol']
        entry_price = filled_order['price']
        size = filled_order['size']
        
        # Stop Loss Order
        if 'stop_loss' in trade_decision:
            stop_loss_order = {
                'symbol': symbol,
                'side': 'sell' if filled_order['side'] == 'buy' else 'buy',
                'size': size,
                'stop_price': trade_decision['stop_loss'],
                'type': 'stop'
            }
            self.active_orders[f"sl_{filled_order['order_id']}"] = stop_loss_order
        
        # Take Profit Order
        if 'take_profit' in trade_decision:
            take_profit_order = {
                'symbol': symbol,
                'side': 'sell' if filled_order['side'] == 'buy' else 'buy',
                'size': size,
                'limit_price': trade_decision['take_profit'],
                'type': 'limit'
            }
            self.active_orders[f"tp_{filled_order['order_id']}"] = take_profit_order
    
    def log_trade(self, trade_result: Dict):
        """تسجيل التداول في قاعدة البيانات"""
        # TODO: تنفيذ حفظ في قاعدة البيانات
        self.logger.info(f"Trade executed: {trade_result}")
    
    async def get_open_orders(self) -> List[Dict]:
        """الحصول على الأوامر المفتوحة"""
        return self.trade_client.get_order_list(status='active')
    
    async def cancel_all_orders(self, symbol: Optional[str] = None):
        """إلغاء جميع الأوامر المفتوحة"""
        if symbol:
            self.trade_client.cancel_all_orders(symbol)
        else:
            # إلغاء جميع الأوامر لجميع الرموز
            orders = await self.get_open_orders()
            for order in orders:
                self.trade_client.cancel_order(order['id'])
```

---

## 💻 التنفيذ التقني {#التنفيذ}

### 1. الملف الرئيسي للنظام

```python
# main.py
import asyncio
import yaml
import logging
from datetime import datetime
from typing import Dict, List
import signal
import sys

from agents.orchestrator_agent import OrchestratorAgent
from agents.market_analysis_agent import MarketAnalysisAgent
from agents.risk_management_agent import RiskManagementAgent
from agents.execution_agent import ExecutionAgent
from monitoring.dashboard import TradingDashboard
from utils.database import DatabaseManager
from utils.logger import setup_logger

class KuCoinTradingSystem:
    """
    النظام الرئيسي للتداول الآلي
    """
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        self.config = self.load_config(config_path)
        self.logger = setup_logger()
        self.running = False
        self.agents = {}
        self.initialize_system()
        
    def load_config(self, path: str) -> Dict:
        """تحميل الإعدادات"""
        with open(path, 'r') as f:
            return yaml.safe_load(f)
    
    def initialize_system(self):
        """تهيئة جميع مكونات النظام"""
        self.logger.info("Initializing Trading System...")
        
        # تهيئة قاعدة البيانات
        self.db = DatabaseManager(self.config['database'])
        
        # تهيئة الوكلاء
        self.agents['orchestrator'] = OrchestratorAgent(self.config)
        self.agents['market_analysis'] = MarketAnalysisAgent(self.config)
        self.agents['risk_management'] = RiskManagementAgent(self.config)
        self.agents['execution'] = ExecutionAgent(self.config['kucoin'])
        
        # تسجيل الوكلاء مع المنسق
        self.agents['orchestrator'].agents_registry = self.agents
        
        # تهيئة لوحة المراقبة
        self.dashboard = TradingDashboard(self.config)
        
        self.logger.info("System initialized successfully")
    
    async def start(self):
        """بدء تشغيل النظام"""
        self.running = True
        self.logger.info("Starting Trading System...")
        
        # بدء المهام المتوازية
        tasks = [
            self.trading_loop(),
            self.monitoring_loop(),
            self.risk_monitoring_loop(),
            self.dashboard.start()
        ]
        
        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            await self.shutdown()
    
    async def trading_loop(self):
        """حلقة التداول الرئيسية"""
        symbols = self.config['trading']['symbols']
        interval = self.config['trading']['interval']
        
        while self.running:
            try:
                for symbol in symbols:
                    # جمع بيانات السوق
                    market_data = await self.agents['market_analysis'].analyze(
                        symbol, 
                        self.config['trading']['timeframe']
                    )
                    
                    # اتخاذ قرار التداول
                    decision = await self.agents['orchestrator'].coordinate_trading_decision(
                        market_data
                    )
                    
                    # تنفيذ القرار إذا كان إيجابياً
                    if decision['action'] != 'HOLD':
                        # تقييم المخاطر
                        risk_assessment = await self.agents['risk_management'].assess(decision)
                        
                        if risk_assessment['approved']:
                            # تنفيذ الصفقة
                            result = await self.agents['execution'].execute_trade({
                                **decision,
                                **risk_assessment
                            })
                            
                            # تحديث حالة المحفظة
                            self.agents['risk_management'].update_portfolio_state(result)
                            
                            # حفظ في قاعدة البيانات
                            await self.save_trade(result)
                            
                            self.logger.info(f"Trade executed: {result}")
                        else:
                            self.logger.info(f"Trade rejected by risk management: {risk_assessment['reasons']}")
                
                # الانتظار قبل الدورة التالية
                await asyncio.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Error in trading loop: {str(e)}")
                await asyncio.sleep(60)  # انتظار دقيقة عند حدوث خطأ
    
    async def monitoring_loop(self):
        """مراقبة الأداء وتحديث لوحة المعلومات"""
        while self.running:
            try:
                # جمع المقاييس
                metrics = {
                    'portfolio': self.agents['risk_management'].get_risk_metrics(),
                    'open_orders': await self.agents['execution'].get_open_orders(),
                    'timestamp': datetime.now()
                }
                
                # تحديث لوحة المعلومات
                await self.dashboard.update(metrics)
                
                # حفظ المقاييس
                await self.save_metrics(metrics)
                
                await asyncio.sleep(5)  # تحديث كل 5 ثوان
                
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
                await asyncio.sleep(10)
    
    async def risk_monitoring_loop(self):
        """مراقبة المخاطر المستمرة"""
        while self.running:
            try:
                risk_metrics = self.agents['risk_management'].get_risk_metrics()
                
                # التحقق من تجاوز الحدود
                if risk_metrics['daily_pnl_percentage'] < -2:
                    self.logger.warning("Daily loss limit approaching!")
                    # يمكن إضافة إجراءات طوارئ هنا
                    
                await asyncio.sleep(30)  # فحص كل 30 ثانية
                
            except Exception as e:
                self.logger.error(f"Error in risk monitoring: {str(e)}")
                await asyncio.sleep(60)
    
    async def save_trade(self, trade: Dict):
        """حفظ الصفقة في قاعدة البيانات"""
        await self.db.insert_trade(trade)
    
    async def save_metrics(self, metrics: Dict):
        """حفظ المقاييس في قاعدة البيانات"""
        await self.db.insert_metrics(metrics)
    
    async def shutdown(self):
        """إيقاف النظام بشكل آمن"""
        self.logger.info("Shutting down Trading System...")
        self.running = False
        
        # إلغاء جميع الأوامر المفتوحة
        await self.agents['execution'].cancel_all_orders()
        
        # حفظ الحالة النهائية
        await self.db.save_final_state({
            'portfolio': self.agents['risk_management'].get_risk_metrics(),
            'timestamp': datetime.now()
        })
        
        # إغلاق الاتصالات
        await self.db.close()
        
        self.logger.info("System shutdown complete")

def signal_handler(signum, frame):
    """معالج إشارات الإيقاف"""
    print("\nShutdown signal received...")
    sys.exit(0)

if __name__ == "__main__":
    # إعداد معالج الإشارات
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # بدء النظام
    system = KuCoinTradingSystem()
    
    try:
        asyncio.run(system.start())
    except KeyboardInterrupt:
        print("\nSystem stopped by user")
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        sys.exit(1)
```

### 2. ملف الإعدادات

```yaml
# config/config.yaml
# إعدادات Google Vertex AI
vertex_ai:
  project_id: "your-project-id"
  location: "us-central1"
  model: "gemini-2.5-pro"

# إعدادات KuCoin
kucoin:
  api_key: ${KUCOIN_API_KEY}
  api_secret: ${KUCOIN_API_SECRET}
  api_passphrase: ${KUCOIN_API_PASSPHRASE}
  url: "https://api.kucoin.com"
  sandbox: false

# إعدادات التداول
trading:
  symbols:
    - "BTC-USDT"
    - "ETH-USDT"
    - "SOL-USDT"
  timeframe: "15min"
  interval: 60  # ثانية
  min_trade_size: 10  # USDT
  max_trade_size: 1000  # USDT

# إعدادات المخاطر
risk:
  max_daily_loss: 0.02  # 2%
  max_position_size: 0.1  # 10%
  max_drawdown: 0.05  # 5%
  risk_reward_ratio: 2.0
  max_open_positions: 5

# إعدادات قاعدة البيانات
database:
  type: "postgresql"
  host: "localhost"
  port: 5432
  name: "trading_db"
  user: ${DB_USER}
  password: ${DB_PASSWORD}
  
# إعدادات المراقبة
monitoring:
  dashboard_port: 8501
  update_interval: 5  # ثانية
  alerts_enabled: true
  alert_email: "your-email@example.com"

# إعدادات السجلات
logging:
  level: "INFO"
  file: "logs/trading_system.log"
  max_size: "100MB"
  backup_count: 10
```

---

## 📊 واجهة المراقبة {#الواجهة}

### Dashboard Implementation

```python
# monitoring/dashboard.py
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
import asyncio
from typing import Dict, List

class TradingDashboard:
    """
    لوحة مراقبة التداول التفاعلية
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.metrics_history = []
        self.trades_history = []
        
    async def start(self):
        """بدء تشغيل لوحة المراقبة"""
        # هذا يعمل في thread منفصل
        st.set_page_config(
            page_title="KuCoin Trading System",
            page_icon="📊",
            layout="wide"
        )
        
        while True:
            self.render()
            await asyncio.sleep(self.config['monitoring']['update_interval'])
    
    def render(self):
        """رسم الواجهة"""
        st.title("🚀 KuCoin Multi-Agent Trading System")
        
        # القسم العلوي - المقاييس الرئيسية
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            self.render_metric("Portfolio Value", "$10,000", "+2.5%")
        
        with col2:
            self.render_metric("Daily P&L", "$250", "+2.5%")
        
        with col3:
            self.render_metric("Win Rate", "65%", "+5%")
        
        with col4:
            self.render_metric("Active Positions", "3/5", "60%")
        
        # القسم الأوسط - الرسوم البيانية
        col1, col2 = st.columns(2)
        
        with col1:
            self.render_portfolio_chart()
        
        with col2:
            self.render_trades_chart()
        
        # القسم السفلي - الجداول
        self.render_open_positions()
        self.render_recent_trades()
        self.render_agent_status()
    
    def render_metric(self, label: str, value: str, delta: str):
        """عرض مقياس واحد"""
        st.metric(label=label, value=value, delta=delta)
    
    def render_portfolio_chart(self):
        """رسم بياني لأداء المحفظة"""
        st.subheader("📈 Portfolio Performance")
        
        # بيانات وهمية للعرض
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        values = pd.Series(range(9500, 10500, 33))
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=values,
            mode='lines+markers',
            name='Portfolio Value',
            line=dict(color='green', width=2)
        ))
        
        fig.update_layout(
            height=400,
            showlegend=True,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_trades_chart(self):
        """رسم بياني للصفقات"""
        st.subheader("📊 Trade Distribution")
        
        # بيانات وهمية
        df = pd.DataFrame({
            'Result': ['Profitable', 'Loss', 'Breakeven'],
            'Count': [65, 30, 5]
        })
        
        fig = px.pie(df, values='Count', names='Result', 
                     color_discrete_map={
                         'Profitable': 'green',
                         'Loss': 'red',
                         'Breakeven': 'gray'
                     })
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    def render_open_positions(self):
        """عرض المراكز المفتوحة"""
        st.subheader("📋 Open Positions")
        
        positions_df = pd.DataFrame({
            'Symbol': ['BTC-USDT', 'ETH-USDT', 'SOL-USDT'],
            'Side': ['LONG', 'LONG', 'SHORT'],
            'Size': ['$500', '$300', '$200'],
            'Entry': ['$45,000', '$3,200', '$120'],
            'Current': ['$45,500', '$3,250', '$118'],
            'P&L': ['+$25', '+$15', '+$10'],
            'P&L %': ['+1.1%', '+1.5%', '+1.0%']
        })
        
        st.dataframe(positions_df, use_container_width=True)
    
    def render_recent_trades(self):
        """عرض الصفقات الأخيرة"""
        st.subheader("📜 Recent Trades")
        
        trades_df = pd.DataFrame({
            'Time': pd.date_range(end=datetime.now(), periods=5, freq='H'),
            'Symbol': ['BTC-USDT', 'ETH-USDT', 'SOL-USDT', 'BTC-USDT', 'ETH-USDT'],
            'Action': ['BUY', 'SELL', 'BUY', 'SELL', 'BUY'],
            'Price': ['$45,000', '$3,200', '$120', '$45,500', '$3,150'],
            'Size': ['$500', '$300', '$200', '$500', '$400'],
            'Result': ['+$25', '+$15', '-$5', '+$30', 'Open']
        })
        
        st.dataframe(trades_df, use_container_width=True)
    
    def render_agent_status(self):
        """عرض حالة الوكلاء"""
        st.subheader("🤖 Agent Status")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.info("**Orchestrator**: Active ✅")
        
        with col2:
            st.info("**Market Analysis**: Processing...")
        
        with col3:
            st.info("**Risk Manager**: Monitoring ⚠️")
        
        with col4:
            st.info("**Execution**: Ready ✅")
    
    async def update(self, metrics: Dict):
        """تحديث البيانات"""
        self.metrics_history.append(metrics)
        
        # الاحتفاظ بآخر 1000 نقطة فقط
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
```

---

## 🔒 الأمان والمخاطر {#الأمان}

### إجراءات الأمان

1. **تشفير المفاتيح**: استخدام متغيرات البيئة وتشفير المفاتيح
2. **حدود API**: تطبيق rate limiting لتجنب الحظر
3. **التحقق من الأوامر**: التحقق المزدوج قبل التنفيذ
4. **النسخ الاحتياطي**: حفظ حالة النظام بشكل دوري
5. **المراقبة المستمرة**: تنبيهات فورية عند الأخطاء

### إدارة المخاطر

1. **Stop Loss إلزامي**: لكل صفقة
2. **حدود يومية**: للخسائر والأرباح
3. **تنويع المراكز**: عدم التركيز في عملة واحدة
4. **اختبار مستمر**: backtesting قبل التطبيق

---

## 🚀 خطوات التشغيل

### 1. التثبيت

```bash
# استنساخ المشروع
git clone https://github.com/your-repo/kucoin-trading-system.git
cd kucoin-trading-system

# إنشاء البيئة الافتراضية
python3.10 -m venv venv
source venv/bin/activate

# تثبيت المتطلبات
pip install -r requirements.txt

# إعداد قاعدة البيانات
python scripts/setup_database.py
```

### 2. الإعدادات

```bash
# إنشاء ملف .env
cat > .env << EOF
KUCOIN_API_KEY=your_api_key
KUCOIN_API_SECRET=your_api_secret
KUCOIN_API_PASSPHRASE=your_passphrase
DB_USER=postgres
DB_PASSWORD=your_db_password
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json
EOF

# تعديل config.yaml حسب احتياجاتك
nano config/config.yaml
```

### 3. الاختبار

```bash
# تشغيل الاختبارات
python -m pytest tests/

# تشغيل في وضع الاختبار (Sandbox)
python main.py --sandbox
```

### 4. التشغيل الفعلي

```bash
# تشغيل النظام
python main.py

# أو باستخدام Docker
docker-compose up -d
```

---

## 📚 الموارد والمراجع

### الوثائق الرسمية
- [Google Vertex AI ADK Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview)
- [KuCoin API Documentation](https://docs.kucoin.com/)
- [TA-Lib Documentation](https://ta-lib.github.io/ta-lib-python/)
- [Backtesting.py Documentation](https://kernc.github.io/backtesting.py/)

### مكتبات GitHub
- [Google ADK](https://github.com/google/adk)
- [KuCoin Python SDK](https://github.com/Kucoin/kucoin-python-sdk)
- [python-kucoin](https://github.com/sammchardy/python-kucoin)

### أدوات إضافية
- [CCXT - Unified API](https://github.com/ccxt/ccxt)
- [Freqtrade](https://github.com/freqtrade/freqtrade)
- [Jesse](https://github.com/jesse-ai/jesse)

---

## 🎯 الخطوات التالية

1. **تحسين الاستراتيجيات**: إضافة ML models للتنبؤ
2. **توسيع الأسواق**: إضافة Futures و Margin Trading
3. **التكامل مع منصات أخرى**: Binance, Bybit
4. **تحسين الواجهة**: إضافة تطبيق موبايل
5. **النشر السحابي**: نقل النظام إلى Google Cloud

---

## ⚠️ تنبيهات مهمة

> **تحذير**: هذا النظام للأغراض التعليمية والبحثية. التداول الآلي ينطوي على مخاطر عالية. اختبر دائماً في بيئة آمنة قبل استخدام أموال حقيقية.

> **ملاحظة**: تأكد من فهمك الكامل للكود وآلية عمل النظام قبل التشغيل الفعلي.

---

## 📞 الدعم والمساعدة

للحصول على المساعدة أو الإبلاغ عن مشاكل:
- افتح issue على GitHub
- راجع الوثائق التفصيلية في مجلد `/docs`
- انضم إلى مجتمع المطورين على Discord

---

**تم إعداد هذا الدليل خصيصاً لمشروعك. حظاً موفقاً في التداول! 🚀**
