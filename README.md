# Moteur de Signaux de Marché en Temps Réel

Pipeline de données autonome qui ingère des flux de données financières en temps réel, applique un filtrage multi-critères, score les actifs par niveau de conviction et envoie des alertes structurées via Telegram.

Construit de bout en bout en Python — de l'ingestion brute d'API jusqu'à l'alerting automatisé.

---

## Architecture

```
┌─────────────────────┐
│      API Marché     │  ← flux de données financières temps réel
└────────┬────────────┘
         │ boucle de polling ~61s
         ▼
┌─────────────────────┐
│      Fetcher        │  ← ingestion HTTP avec retry + backoff
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Filtres de marché  │  ← liquidité, volume, variation de prix,
│                     │    âge, ratio achat/vente, ratio vol/liq
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Filtres on-chain   │  ← nombre de holders, concentration top-10
│  (API Solscan)      │    (optionnel — nécessite une clé API Pro)
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Moteur de scoring  │  ← score de conviction pondéré [0–8]
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Alerting Telegram  │  ← alerte structurée avec toutes les métriques
└─────────────────────┘
```

---

## Fonctionnalités

- **Ingestion temps réel** — interroge l'API de données de marché toutes les ~61 secondes
- **Filtrage multi-couches** — 6 critères de marché + 2 critères on-chain (configurables via `.env`)
- **Scoring de conviction** — score pondéré de 0 à 8 combinant momentum, pression d'achat, intensité du volume et distribution des holders
- **État persistant** — les actifs déjà alertés sont sauvegardés sur disque ; pas de doublon d'alerte au redémarrage
- **Logging structuré** — logs fichier + console pour le monitoring
- **Dégradation gracieuse** — la couche on-chain est optionnelle ; le bot tourne sans clé API
- **Retry avec backoff exponentiel** — gère les limites de taux d'API sans crash
- **Zéro secret dans le code** — toute la configuration via `.env`

---

## Structure du projet

```
market-signal-engine/
├── main.py              # point d'entrée — boucle de scan principale
├── config.py            # chargement de la configuration depuis .env
├── fetcher.py           # ingestion API avec retry/backoff
├── filters.py           # logique de filtrage marché + on-chain
├── scorer.py            # moteur de scoring de conviction
├── alerter.py           # formatage et envoi des alertes Telegram
├── onchain.py           # couche de données on-chain (Solscan)
├── state.py             # persistance de l'état (actifs déjà alertés)
├── .env.example         # template de configuration
├── .gitignore
└── requirements.txt
```

---

## Critères de scoring

| Critère | Signal | Points |
|---|---|---|
| Momentum prix | Variation >50% (1h) | +2 |
| Momentum prix | Variation >20% (1h) | +1 |
| Pression achat | Achats >1.5x ventes (1h) | +2 |
| Pression achat | Achats >1.2x ventes (1h) | +1 |
| Intensité volume | Vol/Liq >80% | +2 |
| Intensité volume | Vol/Liq >50% | +1 |
| Distribution holders | >500 holders | +2 |
| Distribution holders | >200 holders | +1 |
| Risque concentration | Top 10 détient <20% | +1 |
| **Score maximum** | | **8** |

---

## Démarrage rapide

```bash
git clone https://github.com/ChoukriSaid/market-signal-engine
cd market-signal-engine
pip install -r requirements.txt
cp .env.example .env
# Remplir .env avec vos credentials et seuils de filtrage
python main.py
```

---

## Configuration

Tous les paramètres sont définis dans `.env` — aucune modification du code nécessaire pour ajuster la stratégie.

| Variable | Défaut | Description |
|---|---|---|
| `TELEGRAM_TOKEN` | — | Token du bot Telegram (via @BotFather) |
| `TELEGRAM_CHAT_ID` | — | ID de votre chat Telegram |
| `SOLSCAN_API_KEY` | — | Optionnel — active les vérifications on-chain |
| `CHECK_INTERVAL` | 61 | Secondes entre chaque scan |
| `MIN_LIQUIDITY` | 20000 | Liquidité minimale en USD |
| `MAX_LIQUIDITY` | 500000 | Liquidité maximale en USD |
| `MIN_VOLUME_1H` | 20000 | Volume 1h minimum en USD |
| `MIN_PRICE_CHANGE_1H` | 20 | Variation de prix 1h minimale en % |
| `MIN_BUY_SELL_RATIO` | 1.1 | Ratio achat/vente minimum |
| `MIN_HOLDER_COUNT` | 100 | Nombre minimum de holders uniques |
| `MAX_TOP10_HOLDER_PCT` | 30 | % maximum détenu par les 10 premiers wallets |

---

## Roadmap

- [ ] Détection de patterns d'accumulation — prix plat + open interest croissant + funding neutre + volume constant = signal pré-breakout
- [ ] Couche d'analyse on-chain — détecter l'accumulation par des wallets alpha avant le début du momentum
- [ ] Dashboard Streamlit — flux de signaux en temps réel avec historique de scoring
- [ ] Module de backtesting — valider les seuils de filtrage sur données historiques

---

## Stack technique

`Python` · `REST APIs` · `pandas` · `python-telegram-bot` · `python-dotenv` · `logging`

---

## Auteur

Said Choukri — [LinkedIn](https://www.linkedin.com/in/choukrisaid/) · [Portfolio](https://github.com/ChoukriSaid)
