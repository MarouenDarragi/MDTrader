# 🚀 KuCoin Gemini Trading System
## Système de Trading Autonome avec Google Gemini Flash 2.5 Exclusivement

---

## 📌 Vision du Projet

### Objectif Principal
Créer un système de trading **100% autonome** utilisant **exclusivement Google Gemini Flash 2.5** pour analyser le marché spot de KuCoin , découvrir des patterns cachés et exécuter des trades sans intervention humaine.

### Pourquoi Gemini Flash 2.5 ?
- **Gratuit** jusqu'à 15 RPM (requests per minute)
- **Ultra-rapide** (optimisé pour la vitesse)
- **Contexte large** (1M tokens)
- **Multimodal** (peut analyser des graphiques)
- **Excellent pour l'analyse de données structurées**

---

## 🏗️ Architecture Simplifiée avec Gemini Uniquement

```
┌─────────────────────────────────────────────────────┐
│           GOOGLE GEMINI FLASH 2.5                   │
│         (Cerveau Central Unique)                    │
│                                                     │
│  • Pattern Discovery Agent                         │
│  • Technical Analysis Agent                        │
│  • Risk Management Agent                           │
│  • Execution Decision Agent                        │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│            ORCHESTRATEUR LOCAL                      │
│         (Python + Async Processing)                 │
└──────────────────┬──────────────────────────────────┘
                   │
        ┌──────────┼──────────┐
        ▼          ▼          ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│  KuCoin  │ │  Memory  │ │Dashboard │
│   API    │ │    DB    │ │   UI     │
└──────────┘ └──────────┘ └──────────┘
```

---

## 🧠 Configuration de Gemini Flash 2.5

### Setup Initial

```python
# Configuration Gemini
import google.generativeai as genai
from typing import Dict, List
import json

class GeminiTradingBrain:
    """
    Cerveau de trading utilisant uniquement Gemini Flash 2.5
    """
    
    def __init__(self, api_key: str):
        # Configuration du modèle
        genai.configure(api_key=api_key)
        
        # Utilisation de Flash 2.5 pour la vitesse
        self.model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            generation_config={
                'temperature': 0.3,  # Plus déterministe pour le trading
                'top_p': 0.8,
                'top_k': 40,
                'max_output_tokens': 8192,
            }
        )
        
        # Configuration de sécurité minimale pour rapidité
        self.safety_settings = [
            {"category": "HARM_CATEGORY_DANGEROUS", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"}
        ]
```

---

## 🔍 Module 1: Pattern Discovery avec Gemini

### Approche Unique avec Gemini
Gemini Flash 2.5 est particulièrement fort pour **identifier des patterns dans de grandes quantités de données**. On va exploiter cette capacité.

### Prompt Optimisé pour Pattern Discovery

```python
PATTERN_DISCOVERY_PROMPT = """
Tu es un système de pattern recognition avancé analysant le marché crypto.
Tu dois identifier des patterns NON-CONVENTIONNELS dans les données.

DONNÉES DE MARCHÉ:
{market_data}

ANALYSE REQUISE:
1. PATTERNS CACHÉS
   - Cherche des répétitions subtiles dans les prix
   - Identifie des séquences qui précèdent des mouvements
   - Détecte des anomalies dans le volume
   - Trouve des correlations temporelles

2. MICROSTRUCTURE PATTERNS
   - Analyse la distribution des ordres dans le carnet
   - Identifie l'accumulation/distribution
   - Détecte les footprints de gros joueurs
   - Trouve des déséquilibres bid/ask significatifs

3. PATTERNS TEMPORELS
   - Cycles récurrents (horaires, journaliers)
   - Patterns pré/post événements
   - Momentum shifts invisibles
   - Consolidation avant breakout

4. VOLUME PATTERNS
   - Volume profile anomalies
   - Order flow directionnels
   - Liquidité soudaine/retrait
   - Smart money movements

IMPORTANT:
- Ignore RSI, MACD, Moving Averages classiques
- Cherche ce que les autres ne voient pas
- Focus sur les patterns avec edge statistique

RETOURNE UN JSON:
{
  "patterns_found": [
    {
      "name": "nom_du_pattern",
      "description": "description_détaillée",
      "confidence": 0-100,
      "statistical_edge": "pourcentage",
      "entry_conditions": "conditions_précises",
      "expected_outcome": "résultat_attendu",
      "time_horizon": "minutes/heures"
    }
  ],
  "immediate_opportunity": {
    "exists": true/false,
    "action": "BUY/SELL/WAIT",
    "confidence": 0-100,
    "reasoning": "explication"
  }
}
"""
```

---

## 📊 Module 2: Deep Technical Analysis avec Gemini

### Analyse Multi-Layer

```python
TECHNICAL_ANALYSIS_PROMPT = """
Analyse ces données de marché en profondeur. Tu es un expert avec 30 ans d'expérience.

DONNÉES COMPLÈTES:
{full_market_data}

ANALYSE EN 5 COUCHES:

COUCHE 1 - MICROSTRUCTURE:
- Order book imbalance (calcule le ratio exact)
- Bid/ask pressure zones
- Liquidity gaps et leur signification
- Support/resistance dynamiques basés sur le volume

COUCHE 2 - PRICE ACTION AVANCÉE:
- Wyckoff phases (accumulation/distribution)
- Market profile et value area
- Volume clusters significatifs
- Failed auctions et leur implications

COUCHE 3 - ORDER FLOW:
- Net order flow direction
- Large order detection
- Iceberg orders cachés
- Spoofing/layering detection

COUCHE 4 - MARKET DYNAMICS:
- Volatility regime actuel
- Momentum underlying
- Mean reversion potentiel
- Breakout probability

COUCHE 5 - PREDICTIVE SIGNALS:
- Probabilité mouvement haussier: X%
- Probabilité mouvement baissier: Y%
- Probabilité range: Z%
- Cibles et invalidations

GÉNÈRE UN SIGNAL DE TRADING:
{
  "market_state": "trending/ranging/volatile",
  "bias": "bullish/bearish/neutral",
  "confidence": 0-100,
  "action": "BUY/SELL/HOLD",
  "entry_price": prix,
  "stop_loss": prix,
  "take_profit": [TP1, TP2, TP3],
  "position_size": "pourcentage_portfolio",
  "reasoning": "logique_complète",
  "risk_reward": ratio,
  "key_levels": {
    "support": [S1, S2, S3],
    "resistance": [R1, R2, R3]
  }
}
"""
```

---

## 🎯 Module 3: Système de Décision Unifié

### Un Seul Modèle, Plusieurs Rôles

```python
class GeminiUnifiedTrader:
    """
    Système unifié utilisant Gemini pour tous les rôles
    """
    
    def __init__(self, api_key: str):
        self.brain = GeminiTradingBrain(api_key)
        self.memory = TradingMemory()  # Stockage local
        self.state = TradingState()    # État actuel
        
    async def analyze_and_decide(self, market_data: Dict) -> Dict:
        """
        Analyse complète et décision en un seul appel Gemini
        """
        
        # Prompt unifié combinant toutes les analyses
        unified_prompt = f"""
        Tu es un système de trading autonome gérant $10,000 sur KuCoin.
        Tu dois analyser, décider et planifier en une seule réflexion.
        
        DONNÉES ACTUELLES:
        {json.dumps(market_data, indent=2)}
        
        HISTORIQUE RÉCENT:
        {self.memory.get_recent_trades()}
        
        PATTERNS VALIDÉS:
        {self.memory.get_successful_patterns()}
        
        ÉTAT DU PORTFOLIO:
        Capital: ${self.state.capital}
        Positions ouvertes: {self.state.open_positions}
        P&L du jour: {self.state.daily_pnl}%
        
        PROCESSUS DE DÉCISION:
        
        1. DISCOVERY - Trouve des patterns uniques
        2. ANALYSIS - Analyse technique profonde
        3. RISK - Évalue le risque/reward
        4. DECISION - Prend une décision claire
        5. EXECUTION - Planifie l'exécution
        
        RÈGLES STRICTES:
        - Max position: 10% du capital
        - Stop loss obligatoire
        - Risk/Reward minimum: 2:1
        - Pas plus de 3 positions simultanées
        - Si 3 pertes consécutives: pause 30min
        
        RETOURNE:
        {{
          "analysis": {{
            "patterns_detected": [...],
            "market_conditions": "...",
            "key_levels": {{...}}
          }},
          "decision": {{
            "action": "BUY/SELL/HOLD",
            "confidence": 0-100,
            "symbol": "BTC-USDT",
            "reasoning": "..."
          }},
          "execution": {{
            "entry_price": prix,
            "position_size_usdt": montant,
            "stop_loss": prix,
            "take_profit": [TP1, TP2, TP3],
            "strategy": "market/limit/scaled"
          }},
          "risk_metrics": {{
            "risk_reward": ratio,
            "max_loss_usdt": montant,
            "probability_success": pourcentage
          }}
        }}
        """
        
        # Un seul appel à Gemini pour tout
        response = await self.brain.model.generate_content_async(
            unified_prompt,
            safety_settings=self.brain.safety_settings
        )
        
        return self.parse_response(response.text)
```

---

## ⚡ Optimisations Spécifiques pour Gemini

### 1. Rate Limiting Intelligent

```python
class GeminiRateLimiter:
    """
    Gestion optimale des 15 requêtes/minute gratuites
    """
    
    def __init__(self):
        self.requests = deque(maxlen=15)
        self.priority_queue = []
        
    async def execute_with_priority(self, request_type: str):
        """
        Priorisation des requêtes
        """
        priorities = {
            'urgent_signal': 1,     # Signaux de trading urgents
            'pattern_discovery': 2,  # Découverte de patterns
            'analysis': 3,          # Analyse technique
            'learning': 4           # Apprentissage (peut attendre)
        }
        
        # File d'attente avec priorité
        heapq.heappush(self.priority_queue, 
                      (priorities[request_type], request_type))
```

### 2. Context Window Management

```python
def optimize_context_for_gemini(market_data: Dict) -> str:
    """
    Optimise les données pour le contexte de 1M tokens de Gemini
    """
    # Gemini Flash 2.5 a un contexte énorme, on peut envoyer beaucoup
    
    optimized_data = {
        # Données essentielles (toujours incluses)
        'current_price': market_data['price'],
        'volume_24h': market_data['volume'],
        'order_book_summary': {
            'bid_depth_10': sum([b[1] for b in market_data['bids'][:10]]),
            'ask_depth_10': sum([a[1] for a in market_data['asks'][:10]]),
            'spread': market_data['asks'][0][0] - market_data['bids'][0][0]
        },
        
        # Données détaillées (contexte large de Gemini)
        'full_order_book': market_data['order_book'][:100],  # 100 niveaux
        'recent_trades': market_data['trades'][-1000:],      # 1000 trades
        'ohlcv_history': market_data['candles'][-500:],      # 500 bougies
        
        # Patterns et mémoire
        'detected_patterns': market_data.get('patterns', []),
        'previous_predictions': market_data.get('predictions', [])
    }
    
    return json.dumps(optimized_data, separators=(',', ':'))  # Compact JSON
```

### 3. Parallel Pattern Analysis

```python
async def parallel_pattern_discovery(data_chunks: List[Dict]) -> List[Dict]:
    """
    Utilise plusieurs instances Gemini en parallèle (si plusieurs clés API)
    """
    tasks = []
    
    for chunk in data_chunks:
        task = analyze_chunk_with_gemini(chunk)
        tasks.append(task)
    
    # Analyse parallèle de différents timeframes
    results = await asyncio.gather(*tasks)
    
    # Consolidation des patterns trouvés
    all_patterns = []
    for result in results:
        all_patterns.extend(result['patterns'])
    
    # Déduplication et scoring
    unique_patterns = deduplicate_patterns(all_patterns)
    
    return unique_patterns
```

---

## 📈 Stratégies Spécifiques à Gemini

### 1. Multi-Timeframe Analysis

```python
MULTI_TIMEFRAME_PROMPT = """
Analyse ces données sur PLUSIEURS TIMEFRAMES simultanément.
Gemini, utilise ta capacité à traiter de grandes quantités de données.

TIMEFRAMES:
- 1min: {data_1m}   # Scalping patterns
- 5min: {data_5m}   # Micro swings
- 15min: {data_15m} # Intraday trends
- 1h: {data_1h}     # Macro structure

TROUVE:
1. Confluences entre timeframes
2. Divergences significatives
3. Alignements de momentum
4. Points d'entrée optimaux où tous les timeframes s'alignent

SIGNAL FINAL:
Combine tous les timeframes pour un signal haute probabilité.
"""
```

### 2. Pattern Evolution Tracking

```python
PATTERN_EVOLUTION_PROMPT = """
Tu as accès à l'historique des patterns détectés.
Analyse leur ÉVOLUTION dans le temps.

PATTERNS HISTORIQUES:
{historical_patterns}

PATTERNS ACTUELS:
{current_patterns}

QUESTIONS À RÉPONDRE:
1. Quels patterns se renforcent ?
2. Quels patterns s'affaiblissent ?
3. Y a-t-il de nouveaux patterns émergents ?
4. Les patterns actuels sont-ils matures pour un trade ?

DÉCISION:
Basé sur l'évolution des patterns, quelle action prendre maintenant ?
"""
```

---

## 🔄 Boucle d'Exécution Principale

### Architecture Asynchrone Optimisée

```python
class GeminiTradingLoop:
    """
    Boucle principale optimisée pour Gemini
    """
    
    def __init__(self):
        self.gemini = GeminiUnifiedTrader(api_key)
        self.kucoin = KuCoinClient()
        self.cycle_time = 60  # 60 secondes entre analyses
        
    async def run_forever(self):
        """
        Boucle infinie de trading
        """
        while True:
            try:
                # 1. Collecte des données
                market_data = await self.collect_market_data()
                
                # 2. Analyse avec Gemini (1 seul appel)
                decision = await self.gemini.analyze_and_decide(market_data)
                
                # 3. Exécution si signal
                if decision['decision']['action'] != 'HOLD':
                    result = await self.execute_trade(decision)
                    
                    # 4. Learning (bas priorité, peut attendre)
                    asyncio.create_task(self.learn_from_result(result))
                
                # 5. Update dashboard
                await self.update_dashboard(decision)
                
                # 6. Smart sleep (ajuste selon volatilité)
                sleep_time = self.calculate_adaptive_sleep(market_data)
                await asyncio.sleep(sleep_time)
                
            except Exception as e:
                logger.error(f"Erreur: {e}")
                await asyncio.sleep(60)  # Pause en cas d'erreur
    
    def calculate_adaptive_sleep(self, market_data: Dict) -> int:
        """
        Ajuste le temps entre analyses selon la volatilité
        """
        volatility = market_data.get('volatility', 0.02)
        
        if volatility > 0.05:  # Haute volatilité
            return 30  # Analyse toutes les 30 secondes
        elif volatility > 0.03:  # Volatilité moyenne
            return 60  # Analyse toutes les minutes
        else:  # Basse volatilité
            return 120  # Analyse toutes les 2 minutes
```

---

## 💾 Memory System Local

### Stockage Optimisé pour Gemini

```python
class GeminiMemorySystem:
    """
    Système de mémoire optimisé pour contexte Gemini
    """
    
    def __init__(self):
        self.short_term = deque(maxlen=100)  # 100 derniers trades
        self.patterns = {}  # Patterns validés
        self.performance = {}  # Métriques de performance
        
    def prepare_context_for_gemini(self) -> str:
        """
        Prépare le contexte mémoire pour Gemini
        """
        # Gemini peut gérer beaucoup de contexte
        context = {
            'recent_trades': list(self.short_term)[-50:],
            'successful_patterns': self.get_successful_patterns(),
            'failed_patterns': self.get_failed_patterns(),
            'current_streak': self.get_current_streak(),
            'best_performing_setups': self.get_top_setups(),
            'market_regimes': self.get_market_regime_history()
        }
        
        # Compression pour optimiser
        return json.dumps(context, separators=(',', ':'))
    
    def get_successful_patterns(self) -> List[Dict]:
        """
        Retourne les patterns avec >60% de succès
        """
        return [
            p for p in self.patterns.values() 
            if p['success_rate'] > 0.6
        ]
```

---

## 📊 Dashboard Monitoring

### Interface Simplifiée

```python
# dashboard.py
import streamlit as st
import plotly.graph_objects as go

class GeminiTradingDashboard:
    """
    Dashboard pour monitoring du système Gemini
    """
    
    def render(self):
        st.title("🤖 Gemini Trading System - KuCoin Spot")
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Capital", f"${self.capital:,.2f}", 
                     f"{self.daily_pnl:+.2f}%")
        
        with col2:
            st.metric("Win Rate", f"{self.win_rate:.1f}%",
                     f"{self.win_rate_change:+.1f}%")
        
        with col3:
            st.metric("Active Patterns", f"{self.active_patterns}",
                     f"Success: {self.pattern_success:.1f}%")
        
        with col4:
            st.metric("Gemini Calls", f"{self.api_calls}/15",
                     "per minute")
        
        # Graphique principal
        st.subheader("📈 Performance")
        fig = self.create_performance_chart()
        st.plotly_chart(fig, use_container_width=True)
        
        # Patterns détectés
        st.subheader("🔍 Patterns Actifs")
        st.dataframe(self.get_active_patterns())
        
        # Log Gemini
        st.subheader("🧠 Gemini Thinking Process")
        with st.expander("Dernière analyse"):
            st.json(self.last_gemini_analysis)
```

---

## 🚀 Déploiement et Configuration

### Configuration Minimale

```yaml
# config.yaml
gemini:
  api_key: ${GEMINI_API_KEY}
  model: "gemini-2.5-flash"
  requests_per_minute: 15  # Limite gratuite
  temperature: 0.3
  
kucoin:
  api_key: ${KUCOIN_API_KEY}
  api_secret: ${KUCOIN_API_SECRET}
  api_passphrase: ${KUCOIN_API_PASSPHRASE}
  
trading:
  initial_capital: 10000
  max_position_size: 0.1  # 10% max
  max_open_positions: 3
  symbols:
    - BTC-USDT
    - ETH-USDT
    - SOL-USDT
  
risk:
  max_daily_loss: 0.05  # 5%
  stop_loss_percent: 0.02  # 2%
  risk_reward_min: 2.0

system:
  analysis_interval: 60  # secondes
  use_sandbox: false
  debug_mode: true
```

### Script de Lancement

```python
# main.py
import asyncio
from gemini_trader import GeminiTradingLoop
import os
from dotenv import load_dotenv

async def main():
    # Chargement config
    load_dotenv()
    
    # Vérification des clés
    if not os.getenv('GEMINI_API_KEY'):
        print("❌ GEMINI_API_KEY manquante")
        return
    
    print("🚀 Démarrage du Gemini Trading System...")
    print("📊 Marché: KuCoin Spot")
    print("🧠 Modèle: Gemini Flash 2.5")
    print("💰 Capital: $10,000")
    print("-" * 50)
    
    # Lancement du système
    trader = GeminiTradingLoop()
    
    try:
        await trader.run_forever()
    except KeyboardInterrupt:
        print("\n⏹️ Arrêt du système...")
        await trader.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 📈 Résultats Attendus

### Performance Cible

```
MÉTRIQUES CIBLES (6 mois):
├─ ROI: +30-50%
├─ Win Rate: >60%
├─ Sharpe Ratio: >2.0
├─ Max Drawdown: <15%
├─ Patterns découverts: 50+
└─ Trades profitables: 500+
```

### Avantages de Gemini Flash 2.5

1. **Vitesse**: Réponses en <2 secondes
2. **Coût**: Gratuit jusqu'à 15 req/min
3. **Contexte**: 1M tokens = beaucoup de données
4. **Fiabilité**: Infrastructure Google
5. **Évolution**: Mises à jour régulières

---

## 🎯 Prochaines Étapes

### Semaine 1: Foundation
- [ ] Setup Gemini API
- [ ] Connexion KuCoin
- [ ] Premier trade test
- [ ] Dashboard basique

### Semaine 2: Optimization
- [ ] Pattern discovery actif
- [ ] Mémoire persistante
- [ ] Backtesting
- [ ] Métriques avancées

### Semaine 3: Production
- [ ] Mode production 24/7
- [ ] Alertes et monitoring
- [ ] Optimisation prompts
- [ ] Documentation patterns

---

## 🏁 Conclusion

Ce système utilise **exclusivement Google Gemini Flash 2.5** pour créer un trader autonome sophistiqué. Les avantages:

✅ **Un seul modèle** = Simplicité  
✅ **Gratuit** pour commencer  
✅ **Ultra-rapide** pour le trading  
✅ **Contexte énorme** pour l'analyse  
✅ **Évolutif** avec l'API Google  

Le système est conçu pour être **100% autonome** après le lancement, utilisant Gemini pour toutes les décisions de trading.

---

**Status**: 🟢 Prêt pour l'implémentation  
**Modèle**: Google Gemini Flash 2.5 uniquement  
**Budget**: $10,000 capital + $0/mois (version gratuite)  
**Timeline**: 3 semaines pour version complète
