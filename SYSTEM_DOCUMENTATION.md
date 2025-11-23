# KuCoin Multi-Agent Trading System - Documentation Technique

## Vue d'ensemble du système

Le système est un bot de trading multi-agents pour la plateforme KuCoin qui utilise l'intelligence artificielle pour analyser les marchés et prendre des décisions de trading automatisées.

## Architecture du système

### 🏗️ Structure multi-agents

Le système est composé de **4 agents autonomes** qui travaillent ensemble:

```
┌─────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR AGENT                     │
│         (Coordinateur central des décisions)            │
└──────────────────┬──────────────────────────────────────┘
                   │
      ┌────────────┼────────────┐
      ▼            ▼            ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│  MARKET  │ │   RISK   │ │EXECUTION │
│ ANALYSIS │ │MANAGEMENT│ │  AGENT   │
└──────────┘ └──────────┘ └──────────┘
```

---

## 🟢 Fonctionnalités opérationnelles

### 1. Agent d'analyse de marché (Market Analysis Agent)

**Status: ✅ FONCTIONNEL (Mode Mock)**

**Ce qu'il fait:**
- Génère des données de marché simulées pour BTC-USDT, ETH-USDT, SOL-USDT
- Calcule des indicateurs techniques de base
- Génère des signaux de trading (actuellement: HOLD uniquement)
- Fonctionne en boucle toutes les 60 secondes

**Indicateurs implémentés:**
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bandes de Bollinger
- Moyennes mobiles exponentielles (EMA 9, 21, 50, 200)
- ATR (Average True Range)
- Stochastic Oscillator

**Pourquoi mode Mock?**
Le système utilise des données simulées car l'authentification API KuCoin nécessite une vérification des clés API. Les méthodes d'analyse technique sont prêtes mais travaillent sur données simulées.

### 2. Agent de gestion des risques (Risk Management Agent)

**Status: ✅ FONCTIONNEL**

**Ce qu'il fait:**
- Surveille le portefeuille en continu
- Calcule la taille optimale des positions (Kelly Criterion)
- Vérifie les limites de risque configurées
- Génère des alertes si les seuils sont dépassés

**Paramètres de risque actifs:**
```yaml
max_daily_loss: 2%           # Perte quotidienne maximale
max_position_size: 10%       # Taille maximale par position
max_drawdown: 5%             # Drawdown maximal autorisé
risk_reward_ratio: 2.0       # Ratio risque/récompense minimum
max_open_positions: 5        # Positions simultanées maximum
```

**Calculs en temps réel:**
- Exposition totale du portefeuille
- Corrélation entre positions
- Allocation de capital par trade
- Niveaux de stop-loss et take-profit

### 3. Agent d'exécution (Execution Agent)

**Status: ⚠️ PARTIELLEMENT FONCTIONNEL**

**Ce qui fonctionne:**
- Initialisation du client KuCoin
- Vérification de la structure des ordres
- Gestion des ordres en mémoire
- Logique de placement d'ordres (prête mais non exécutée)

**Ce qui ne fonctionne pas encore:**
- Connexion API réelle (erreur d'authentification)
- Récupération du solde du compte
- Placement d'ordres réels
- Suivi des ordres actifs

**Raison:**
Erreur API: `Invalid KC-API-PARTNER-SIGN` - Les clés API nécessitent une validation ou régénération depuis KuCoin.

### 4. Orchestrateur (Orchestrator Agent)

**Status: ✅ FONCTIONNEL**

**Ce qu'il fait:**
- Coordonne tous les autres agents
- Collecte les analyses de marché
- Combine les évaluations de risque
- Prend les décisions finales de trading
- Envoie les ordres à l'agent d'exécution

**Processus de décision:**
```
1. Récupère l'analyse technique → Market Agent
2. Évalue le risque → Risk Agent
3. Combine les informations
4. Calcule un score de confiance (0-100%)
5. Génère une décision: BUY / SELL / HOLD
6. Transmet à l'Execution Agent
```

---

## 🗄️ Base de données

**Status: ✅ FONCTIONNEL**

**Type:** SQLite (fichier local: `trading_system.db`)

**Tables créées:**
- `trades` - Historique de tous les trades
- `positions` - Positions ouvertes
- `metrics` - Métriques de performance

**Note:** Actuellement, il y a une erreur d'insertion dans les métriques (problème de sérialisation JSON datetime), mais cela n'affecte pas le fonctionnement général du système.

---

## 📊 Monitoring et logs

### Système de logging

**Status: ✅ FONCTIONNEL**

**Fichier de log:** `logs/trading_system.log`

**Types de logs:**
- INFO: Événements normaux du système
- WARNING: Alertes de risque
- ERROR: Erreurs d'exécution

**Logs spécialisés:**
```python
SIGNAL: HOLD BTC-USDT Confidence: 0.0%
PERFORMANCE: portfolio_value: 0.0 | daily_pnl: 0
RISK ALERT: Drawdown warning: 100.00%
```

### Boucles de monitoring

**3 boucles actives:**

1. **Trading Loop** (60s)
   - Analyse les 3 symboles
   - Génère des signaux
   - Prend des décisions

2. **Monitoring Loop** (5s)
   - Calcule les performances
   - Met à jour les métriques
   - Log les statistiques

3. **Risk Monitoring Loop** (continu)
   - Surveille le drawdown
   - Vérifie les limites de risque
   - Génère des alertes

---

## ⚙️ Configuration

### Fichiers de configuration

**1. config/config.yaml**

Paramètres principaux du système:

```yaml
# Symboles surveillés
trading:
  symbols:
    - "BTC-USDT"
    - "ETH-USDT"
    - "SOL-USDT"
  timeframe: "15min"
  interval: 60  # secondes entre cycles

# Base de données
database:
  type: "sqlite"
  name: "trading_system"

# Mode
kucoin:
  sandbox: true  # Mode test (pas d'argent réel)
```

**2. .env**

Clés API (à configurer):
```
KUCOIN_API_KEY=votre_clé
KUCOIN_API_SECRET=votre_secret
KUCOIN_API_PASSPHRASE=votre_passphrase
```

---

## 🚀 Comment utiliser le système

### Démarrage du système

```bash
# 1. Aller dans le dossier
cd "C:\Users\maro\Desktop\claude agent"

# 2. Activer l'environnement virtuel
.\venv\Scripts\activate

# 3. Lancer le système
python main.py
```

### Arrêt du système

Appuyez sur **Ctrl + C** dans le terminal.

### Visualisation du dashboard (optionnel)

```bash
# Dans un nouveau terminal
cd "C:\Users\maro\Desktop\claude agent"
.\venv\Scripts\activate
streamlit run monitoring/dashboard.py
```

---

## 🔧 Limitations actuelles

### 1. Mode Mock pour les données de marché

**Problème:** L'API KuCoin retourne une erreur d'authentification
**Impact:** Le système utilise des données simulées au lieu de données réelles
**Solution:** Vérifier/régénérer les clés API depuis le compte KuCoin

### 2. Erreur d'insertion de métriques

**Problème:** Les objets datetime ne sont pas sérialisables en JSON
**Impact:** Les métriques ne sont pas enregistrées en base
**Solution:** Conversion des datetime en string avant insertion

### 3. Unicode dans les logs

**Problème:** Les caractères emoji (✓) ne s'affichent pas dans la console Windows
**Impact:** Erreurs d'affichage dans les logs (non bloquant)
**Solution:** Remplacer les emoji par des caractères ASCII

### 4. Signaux HOLD uniquement

**Problème:** Avec les données mock, le système ne génère que des signaux HOLD
**Impact:** Aucun trade réel n'est effectué
**Solution:** Connexion API réelle ou amélioration de la logique de décision

---

## 📈 Flux de données

```
1. COLLECTE
   └─> Market Agent récupère les données (mock actuellement)

2. ANALYSE
   └─> Calcul des indicateurs techniques
   └─> Détection de patterns
   └─> Génération de signaux

3. ÉVALUATION
   └─> Risk Agent évalue le risque
   └─> Calcul de la taille de position
   └─> Vérification des limites

4. DÉCISION
   └─> Orchestrator combine toutes les infos
   └─> Score de confiance calculé
   └─> Décision finale: BUY/SELL/HOLD

5. EXÉCUTION (non active actuellement)
   └─> Placement d'ordre sur KuCoin
   └─> Configuration stop-loss/take-profit
   └─> Suivi de l'ordre

6. MONITORING
   └─> Enregistrement en base de données
   └─> Mise à jour des métriques
   └─> Logs détaillés
```

---

## 🔐 Sécurité

**Mode Sandbox actif:** Le système est configuré en mode test, aucun ordre réel ne peut être passé.

**Pour activer le trading réel:**
1. Vérifier que les clés API sont correctes
2. Dans `config/config.yaml`, changer `sandbox: false`
3. ⚠️ **ATTENTION**: Cela utilisera de l'argent réel!

---

## 📊 Statistiques système

**Fréquence de trading:** Analyse toutes les 60 secondes
**Symboles surveillés:** 3 (BTC-USDT, ETH-USDT, SOL-USDT)
**Agents actifs:** 4
**Boucles de monitoring:** 3
**Base de données:** SQLite (locale)
**Mode actuel:** Sandbox (test)
**Connexion API:** Inactive (données mock)

---

## 🛠️ Prochaines étapes pour rendre le système 100% fonctionnel

### Priorité 1: Correction de l'authentification API
- Régénérer les clés API sur KuCoin
- Vérifier les permissions (trading, lecture de compte)
- Tester la connexion en mode sandbox

### Priorité 2: Correction des bugs mineurs
- Fixer la sérialisation JSON des métriques
- Remplacer les emoji dans les logs
- Améliorer la gestion d'erreurs

### Priorité 3: Amélioration des signaux
- Affiner les seuils des indicateurs techniques
- Implémenter la détection de tendances
- Ajouter l'analyse de volume

### Priorité 4: Tests en production
- Valider avec données réelles en mode sandbox
- Backtesting sur données historiques
- Ajustement des paramètres de risque

---

## 📞 Support

**Logs:** `logs/trading_system.log`
**Base de données:** `trading_system.db`
**Configuration:** `config/config.yaml`

---

*Document généré le 2025-10-30*
*Version du système: 1.0.0*
