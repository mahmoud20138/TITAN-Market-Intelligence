<h1 align="center">TITAN Market Intelligence</h1>

<p align="center">
  <strong>138-Module Multi-Agent AI Market Intelligence System</strong><br>
  10 Senior Analysts &bull; 55 Sub-Agents &bull; Real-Time Consensus Engine &bull; MetaTrader 5 &bull; FastAPI Dashboard
</p>

<p align="center">
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/stargazers"><img src="https://img.shields.io/github/stars/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&logo=github&color=gold" alt="Stars"></a>
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/forks"><img src="https://img.shields.io/github/forks/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&logo=github&color=blue" alt="Forks"></a>
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/issues"><img src="https://img.shields.io/github/issues/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&color=red" alt="Issues"></a>
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/pulls"><img src="https://img.shields.io/github/issues-pr/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&color=green" alt="PRs"></a>
  <img src="https://img.shields.io/github/last-commit/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&color=brightgreen" alt="Last Commit">
  <img src="https://img.shields.io/github/repo-size/mahmoud20138/TITAN-Market-Intelligence?style=for-the-badge&color=orange" alt="Repo Size">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/MetaTrader5-5.0+-E44332?style=flat-square&logoColor=white" alt="MT5">
  <img src="https://img.shields.io/badge/WebSocket-Live-FF6C37?style=flat-square&logoColor=white" alt="WebSocket">
  <img src="https://img.shields.io/badge/XGBoost-2.0+-1F77B4?style=flat-square" alt="XGBoost">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License">
  <img src="https://img.shields.io/badge/Status-Production-brightgreen?style=flat-square" alt="Status">
  <img src="https://img.shields.io/badge/PRs-Welcome-blueviolet?style=flat-square" alt="PRs Welcome">
  <img src="https://img.shields.io/badge/Made%20with-%E2%9D%A4-red?style=flat-square" alt="Made with Love">
</p>

---

## About

> **138-module multi-analyst market intelligence system** -- macro, cross-asset, geopolitical, alternative data analysts with FastAPI, multi-AI providers, ML, and Telegram/email alerts

TITAN Market Intelligence is a production-grade, multi-agent AI system designed to function like a real institutional research desk. It deploys 10 specialized senior analysts (each commanding 4-8 sub-agents for a total of 55) that analyze markets in parallel across every dimension -- from price structure and quantitative signals to macroeconomics, sentiment, cross-asset correlations, sector rotation, volatility regimes, seasonal patterns, geopolitical risks, and alternative data. A Chief Investment Officer (CIO) engine fuses all analyst outputs through a weighted consensus algorithm with conflict detection and regime-adaptive adjustments, producing conviction-scored recommendations delivered in real-time via a FastAPI dashboard, WebSocket streaming, Telegram, Email, Discord, and Slack alerts.

---

## Table of Contents

- [What is TITAN?](#what-is-titan)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [The 10 Senior Analysts & 55 Sub-Agents](#the-10-senior-analysts--55-sub-agents)
- [Consensus Engine (CIO)](#consensus-engine-cio)
- [ML / AI Models](#ml--ai-models)
- [Supported Instruments (25+)](#supported-instruments-25)
- [Data Sources & APIs](#data-sources--apis)
- [FastAPI Dashboard & REST API](#fastapi-dashboard--rest-api)
- [LLM Integration (4 Providers)](#llm-integration-4-providers)
- [Scan Scheduler](#scan-scheduler)
- [Alert System](#alert-system)
- [Data Pipeline](#data-pipeline)
- [Results & Output Example](#results--output-example)
- [Project Structure (138 Modules)](#project-structure-138-modules)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Tech Stack](#tech-stack)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## What is TITAN?

TITAN Market Intelligence is a **production-grade multi-agent AI system** that simulates a real investment research desk:

- **10 specialist senior analysts** run in parallel, each with 4-8 dedicated sub-agents (55 total)
- Each analyst specializes in a unique domain: market structure, quantitative signals, macro economics, sentiment, cross-asset correlations, sector rotation, volatility, seasonal cycles, geopolitics, and alternative data
- A **Chief Investment Officer (CIO)** fuses all 10 analyst verdicts through a **weighted consensus algorithm** with conflict detection
- Produces **conviction-scored recommendations** (1-5 stars) with full audit trails
- Powered by **9 ML models** (LSTM, Transformer, CNN, XGBoost, HMM, GARCH, Kalman Filter, Autoencoder, Hurst Exponent)
- Integrated with **MetaTrader 5** for live data with **Geometric Brownian Motion simulation fallback**
- Delivers results via a **6-page FastAPI dashboard** with **30+ REST API endpoints** and **WebSocket streaming**
- Sends alerts through **Telegram, Email, Discord, Slack, and custom webhooks**
- Generates **AI-powered trading narratives** using 4 LLM providers (Ollama, OpenAI, Anthropic, ZAI)

> Supports **Forex, Indices, Commodities, Crypto, and US Stocks** across **25+ instruments** on **9 timeframes**.

---

## Key Features

| Category | Features |
|----------|----------|
| **Multi-Agent Architecture** | 10 senior analysts, 55 sub-agents, 2-tier hierarchy, parallel execution, 10s timeout per sub-agent |
| **Consensus Engine** | Weighted fusion, regime-adaptive weights, conflict detection, bimodal distribution analysis |
| **ML Models** | LSTM, Transformer, CNN, XGBoost, HMM, GARCH, Kalman Filter, Autoencoder, Hurst Exponent |
| **Live Data** | MetaTrader 5 bridge (thread-safe), multi-timeframe OHLCV, tick data, order book L2 |
| **Fallback Data** | Geometric Brownian Motion simulation with symbol-specific volatility |
| **3-Layer Cache** | L1 (in-memory LRU, 1000 entries) + L2 (Redis) + L3 (PostgreSQL) |
| **Dashboard** | 6 HTML pages, 30+ REST endpoints, WebSocket real-time streaming |
| **AI Narratives** | 4 LLM providers (Ollama/OpenAI/Anthropic/ZAI), priority-based fallback, hot-reload config |
| **Alerts** | Telegram, Email (SMTP), Discord, Slack, custom webhooks with HMAC signing |
| **Scheduler** | 5 scan types (90s to 7 days), manual trigger API, analyst selection per tier |
| **Error Resilience** | Graceful degradation at every layer, auto-reconnect, data validation, partial results |
| **Audit Trail** | Full weight audit, consensus math, system health, sub-agent coverage on every recommendation |

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                        FASTAPI WEB LAYER                             │
│              REST API (30+ Endpoints) + WebSocket                    │
│                     6 Dashboard HTML Pages                           │
├──────────────────────────────────────────────────────────────────────┤
│                           CIO ENGINE                                 │
│              Consensus Fusion + Conflict Detection                   │
│              Regime-Adaptive Weights + Conviction Scoring            │
├──────────────────────────────────────────────────────────────────────┤
│                        EVENT BUS (Pub/Sub)                           │
│               Async Messaging + TTL + Priority Levels                │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐      │
│  │Struct.  │ │Quant.   │ │Macro    │ │Sentim.  │ │Cross-   │      │
│  │ 18% w   │ │ 14% w   │ │ 13% w   │ │ 11% w   │ │Asset 10%│      │
│  │ 6 subs  │ │ 8 subs  │ │ 6 subs  │ │ 6 subs  │ │ 6 subs  │      │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘      │
│       │           │           │           │           │             │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐     │
│  │Sector   │ │Volatil. │ │Seasonal │ │Geopol.  │ │Alt-Data │     │
│  │ 10% w   │ │ 8% w    │ │ 6% w    │ │ 5% w    │ │ 5% w    │     │
│  │ 5 subs  │ │ 5 subs  │ │ 4 subs  │ │ 4 subs  │ │ 5 subs  │     │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘     │
│                    10 SENIOR ANALYSTS                                │
│                    55 SUB-AGENTS                                     │
├──────────────────────────────────────────────────────────────────────┤
│                       DATA MANAGER                                   │
│          Cache (L1/L2) → MT5 Bridge → Simulation                    │
├──────────┬──────────┬──────────┬──────────┬──────────┬──────────────┤
│   MT5    │  Yahoo   │  Alpha   │   FRED   │  NewsAPI │   Social     │
│  Bridge  │ Finance  │ Vanguard │   API    │          │  APIs        │
├──────────┴──────────┴──────────┴──────────┴──────────┴──────────────┤
│                        ALERT MANAGER                                 │
│        Telegram │ Email │ Discord │ Slack │ Custom Webhooks         │
├──────────────────────────────────────────────────────────────────────┤
│                     AI NARRATIVE ENGINE                              │
│       Ollama │ OpenAI │ Anthropic │ ZAI (Fallback Chain)            │
└──────────────────────────────────────────────────────────────────────┘
```

### Data Flow Diagram

```
MT5 OHLCV (M1/M5/M15/H1/H4/D1/W1/MN1)  or  Simulated GBM Data
        │
        ▼
┌─────────────────────────┐
│   DataManager           │
│   Cache → MT5 → Sim     │
│   Multi-TF Fetch        │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────────────────────┐
│   10 Senior Analysts (Parallel Async)   │
│   ┌──────────────────────────────────┐  │
│   │  55 Sub-Agents (Concurrent)      │  │
│   │  10s Timeout Per Sub-Agent       │  │
│   │  Auto-Confidence Penalty (20%)   │  │
│   └──────────────────────────────────┘  │
└───────────────────┬─────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│   CIO Consensus Fusion                  │
│   Weighted Scores + Conflict Detection  │
│   Bimodal Analysis + Agreement %        │
└───────────────────┬─────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│   Recommendation Output                 │
│   Verdict + Conviction (1-5 Stars)      │
│   Composite Score (-3 to +3)            │
│   Full Weight Audit Trail               │
└──┬──────────┬──────────┬──────────┬─────┘
   │          │          │          │
   ▼          ▼          ▼          ▼
Dashboard  WebSocket  Alerts    AI Narrative
(6 Pages)  (Live)   (5 Ch)    (4 Providers)
```

---

## The 10 Senior Analysts & 55 Sub-Agents

### Analyst Overview

| # | Analyst | Weight | Sub-Agents | Domain |
|---|---------|--------|------------|--------|
| 1 | **Market Structure** | 18% | 6 | Smart Money Concepts: Order Blocks, FVGs, Liquidity Sweeps, Wyckoff |
| 2 | **Quantitative** | 14% | 8 | ML/AI Models: LSTM, Transformer, CNN, XGBoost + Indicators |
| 3 | **Macro Strategy** | 13% | 6 | Economics: Central Banks, Rates, CPI/GDP, Employment |
| 4 | **Sentiment & Flow** | 11% | 6 | Market Sentiment: COT, Retail, News, Social, Positioning |
| 5 | **Cross-Asset** | 10% | 6 | Inter-Market: Correlations, Divergences, Currency Strength |
| 6 | **Sector Rotation** | 10% | 5 | Sector Analysis: Rotation, Relative Strength, Style Shifts |
| 7 | **Volatility Regime** | 8% | 5 | Volatility: ATR, VIX, Squeeze, Clustering, Regime Detection |
| 8 | **Seasonal Cycles** | 6% | 4 | Calendar Patterns: Seasonality, Cycles, Monthly Anomalies |
| 9 | **Geopolitical** | 5% | 4 | Geopolitics: Risk Events, Sanctions, Trade Wars, Elections |
| 10 | **Alternative Data** | 5% | 5 | Alt Data: Satellite, Credit Cards, Web Traffic, Supply Chain |

> Weights are **regime-adaptive**: trending markets boost Market Structure (1.4x), ranging markets boost Quantitative and Sentiment.

### Complete Sub-Agent Breakdown

#### 1. Market Structure Analyst (18% Weight, 6 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Order Block Detector | `1.1_order_block_detector` | Identifies institutional order blocks with ATR-based displacement validation |
| FVG Detector | `1.2_fvg_detector` | Detects Fair Value Gaps (3-pip minimum) for imbalance zones |
| Liquidity Mapper | `1.3_liquidity_mapper` | Maps liquidity pools at swing highs/lows for sweep targets |
| Structure Mapper | `1.4_structure_mapper` | Tracks Break of Structure (BOS) and Change of Character (CHoCH) |
| Premium/Discount Killzone | `1.5_premium_discount_killzone` | Identifies PD zones and session-based killzones (Asian/London/NY) |
| Wyckoff Detector | `1.6_wyckoff_detector` | 5-phase Wyckoff analysis (A-E) with Spring and UTAD detection |

#### 2. Quantitative Analyst (14% Weight, 8 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Regime Detector | `2.1_regime_detector` | HMM + Hurst Exponent + GARCH for market regime classification |
| Statistical Signals | `2.2_statistical_signals` | Z-score analysis + Kalman Filter for signal extraction |
| Modern Indicators | `2.3_modern_indicators` | VWAP, Squeeze Momentum, WaveTrend oscillator |
| LSTM Predictor | `2.4_lstm_predictor` | Deep Learning LSTM for time-series price prediction |
| XGBoost Classifier | `2.5_xgboost_classifier` | Gradient-boosted direction classification (UP/DOWN/FLAT) |
| Transformer Predictor | `2.6_transformer_predictor` | Temporal Fusion Transformer for multi-horizon forecasting |
| Pattern CNN | `2.7_pattern_cnn` | Convolutional Neural Network for chart pattern recognition |
| Anomaly Detector | `2.8_anomaly_detector` | Autoencoder-based anomaly and outlier detection |

#### 3. Macro Strategy Analyst (13% Weight, 6 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Central Bank Tracker | `3.1_central_bank_tracker` | Fed, ECB, BOJ, BOE policy tracking with hawkish/dovish scoring |
| Economic Calendar | `3.2_economic_calendar_analyzer` | Impact-weighted economic event analysis (NFP, CPI, GDP) |
| Interest Rate Analyzer | `3.3_interest_rate_analyzer` | Rate differential analysis, yield curve shape detection |
| Inflation Monitor | `3.4_inflation_monitor` | CPI, PPI, Core PCE tracking with trend direction |
| GDP Tracker | `3.5_gdp_tracker` | GDP growth rate analysis with revision tracking |
| Employment Analyzer | `3.6_employment_analyzer` | NFP, unemployment rate, wage growth analysis |

#### 4. Sentiment & Flow Analyst (11% Weight, 6 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| COT Analyzer | `4.1_cot_analyzer` | Commitment of Traders analysis with contrarian signals |
| Retail Sentiment | `4.2_retail_sentiment_tracker` | Retail positioning with contrarian flip detection |
| News Sentiment | `4.3_news_sentiment_analyzer` | NLP-based news sentiment scoring (NewsAPI) |
| Social Sentiment | `4.4_social_sentiment_tracker` | Reddit + StockTwits sentiment aggregation |
| Positioning Analyzer | `4.5_positioning_analyzer` | Institutional positioning via COT decomposition |
| Flow Analyzer | `4.6_flow_analyzer` | Fund flow tracking and smart money detection |

#### 5. Cross-Asset Analyst (10% Weight, 6 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Correlation Matrix | `5.1_correlation_matrix_analyzer` | Dynamic rolling correlation across all instruments |
| Divergence Detector | `5.2_divergence_detector` | Cross-asset divergence identification |
| Lead-Lag Analyzer | `5.3_lead_lag_analyzer` | Lead-lag relationships between asset classes |
| Currency Strength | `5.4_currency_strength_analyzer` | Multi-currency strength index calculation |
| Bond-Equity Analyzer | `5.5_bond_equity_analyzer` | Bond-equity correlation and risk signal |
| Commodity-FX Analyzer | `5.6_commodity_fx_analyzer` | Commodity currency correlation (AUD, CAD) |

#### 6. Sector Rotation Analyst (10% Weight, 5 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Sector Performance | `6.1_sector_performance_tracker` | Real-time sector performance ranking |
| Rotation Detector | `6.2_rotation_detector` | Sector rotation pattern detection |
| Relative Strength | `6.3_relative_strength_analyzer` | RSR (Relative Strength Ratio) across sectors |
| Leaders & Laggards | `6.4_leaders_laggards_analyzer` | Top/bottom sector identification |
| Style Rotation | `6.5_style_rotation_analyzer` | Growth vs. Value vs. Momentum rotation |

#### 7. Volatility Regime Analyst (8% Weight, 5 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| ATR Analyzer | `7.1_atr_analyzer` | ATR-based volatility measurement across timeframes |
| Volatility Index | `7.2_volatility_index_tracker` | VIX and implied volatility tracking |
| Squeeze Detector | `7.3_squeeze_detector` | Bollinger Band + Keltner Channel squeeze detection |
| Vol Clustering | `7.4_vol_clustering` | GARCH-based volatility clustering analysis |
| Regime Detector | `7.5_regime_detector` | Volatility regime classification (LOW/NORMAL/HIGH/EXTREME) |

#### 8. Seasonal Cycles Analyst (6% Weight, 4 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Seasonality Analyzer | `8.1_seasonality_analyzer` | Historical seasonal return patterns |
| Cycle Detector | `8.2_cycle_detector` | Dominant cycle period identification |
| Calendar Patterns | `8.3_calendar_pattern_analyzer` | Day-of-week, month-end, holiday effects |
| Monthly Seasonality | `8.4_monthly_seasonality_analyzer` | Monthly return distribution analysis |

#### 9. Geopolitical Analyst (5% Weight, 4 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Geopolitical Risk | `9.1_geopolitical_risk_monitor` | Global geopolitical risk scoring |
| Trade War Tracker | `9.2_trade_war_tracker` | Tariff and trade policy impact analysis |
| Sanctions Monitor | `9.3_sanctions_monitor` | Economic sanctions tracking and impact |
| Election Calendar | `9.4_election_calendar_analyzer` | Global election schedule and market impact |

#### 10. Alternative Data Analyst (5% Weight, 5 Sub-Agents)

| Sub-Agent | Agent ID | What It Does |
|-----------|----------|-------------|
| Satellite Data | `10.1_satellite_data_analyzer` | Satellite imagery signals (parking lots, oil tanks) |
| Credit Card Data | `10.2_credit_card_data_analyzer` | Consumer spending trend analysis |
| Web Traffic | `10.3_web_traffic_analyzer` | Website traffic-based revenue signals |
| App Analytics | `10.4_app_analytics_analyzer` | App download and usage signals |
| Supply Chain | `10.5_supply_chain_analyzer` | Supply chain disruption tracking |

---

## Consensus Engine (CIO)

The **Chief Investment Officer (CIO)** is the master orchestrator that collects all 10 analyst reports and produces a final conviction-scored recommendation.

### How It Works

```
Step 1: Each analyst returns Verdict (-2.0 to +2.0) + Confidence (0-100%)
Step 2: CIO applies regime-adaptive dynamic weights
Step 3: Computes composite_score = weighted average of all verdicts
Step 4: Maps composite_score to 7-level verdict scale
Step 5: Calculates conviction stars (1-5) based on agreement factor
Step 6: Detects consensus distribution type
Step 7: Generates full audit trail + AI narrative
```

### 7-Level Verdict Scale

| Score Range | Verdict | Stars | Signal Strength |
|-------------|---------|-------|-----------------|
| > +1.2 | **STRONG_BULLISH** | 5 | Extremely bullish consensus |
| +0.7 to +1.2 | **BULLISH** | 4 | Clear bullish consensus |
| +0.3 to +0.7 | **LEAN_BULLISH** | 3 | Moderate bullish lean |
| -0.3 to +0.3 | **NEUTRAL** | 2 | No clear direction |
| -0.7 to -0.3 | **LEAN_BEARISH** | 3 | Moderate bearish lean |
| -1.2 to -0.7 | **BEARISH** | 4 | Clear bearish consensus |
| < -1.2 | **STRONG_BEARISH** | 5 | Extremely bearish consensus |

### Consensus Distribution Types

| Distribution | Meaning |
|-------------|---------|
| `UNIMODAL_CONSENSUS` | Strong agreement (>70% same direction) |
| `UNIMODAL_BULLISH` | Majority bullish, some neutral |
| `UNIMODAL_BEARISH` | Majority bearish, some neutral |
| `BIMODAL` | Analysts split bullish/bearish -- conviction reduced |
| `DISPERSED` | No clear consensus -- very low conviction |

### Conflict Detection

- Detects **bimodal distributions** (analysts split between bullish and bearish)
- Tracks **agreement percentage** (e.g., "7/10 bullish, 2/10 neutral, 1/10 bearish")
- **Reduces conviction** when analysts disagree
- Minimum **7 analysts** required for a valid recommendation
- If fewer analysts available, **falls back** to all available analysts

### Expected Magnitude Classification

| Magnitude | Composite Score | Description |
|-----------|----------------|-------------|
| EXTREME | >= 1.2 | Very strong directional move expected |
| SIGNIFICANT | >= 0.7 | Strong directional move expected |
| MODERATE | >= 0.3 | Moderate directional move expected |
| MINIMAL | < 0.3 | Small or no directional move expected |

### Regime-Adaptive Weights

| Market Regime | Weight Adjustments |
|---------------|-------------------|
| Trending Up | Market Structure boosted 1.4x |
| Trending Down | Market Structure boosted 1.4x |
| Mean Reverting | Quantitative boosted 1.3x, Sentiment boosted 1.2x |
| High Volatility | Volatility Regime boosted 1.5x |
| Compression | Quantitative boosted 1.3x |

### Performance-Based Adjustments

| Analyst Performance | Adjustment |
|-------------------|------------|
| Hot (accuracy >= 70%) | Weight boosted 1.1x |
| Cold (accuracy <= 40%) | Weight penalized 0.7x |

---

## ML / AI Models

| Model | Type | Sub-Agent | Analyst | Purpose |
|-------|------|-----------|---------|---------|
| **LSTM** | Deep Learning (Recurrent) | `lstm_predictor` | Quantitative | Time-series price prediction |
| **Transformer** | Temporal Fusion | `transformer_predictor` | Quantitative | Multi-horizon forecasting |
| **CNN** | Convolutional Neural Net | `pattern_cnn` | Quantitative | Chart pattern recognition |
| **XGBoost** | Gradient Boosting | `xgboost_classifier` | Quantitative | Direction classification (UP/DOWN/FLAT) |
| **Autoencoder** | Unsupervised Deep Learning | `anomaly_detector` | Quantitative | Anomaly and outlier detection |
| **HMM** | Hidden Markov Model | `regime_detector` | Quantitative | Market regime classification |
| **GARCH** | Volatility Model | `vol_clustering` | Volatility | Volatility clustering prediction |
| **Kalman Filter** | State Estimation | `statistical_signals` | Quantitative | Signal extraction from noisy data |
| **Hurst Exponent** | Fractal Analysis | `regime_detector` | Quantitative | Trend vs mean-reversion detection |

### ML Voting Mechanism

The 3 primary ML models (LSTM, XGBoost, Transformer) **vote independently** and their agreement is measured:

```
3/3 Agree  →  High confidence boost (+15%)
2/3 Agree  →  Moderate confidence
1/3 Agree  →  Low confidence, reduced weight
```

---

## Supported Instruments (25+)

| Category | Instruments | Count |
|----------|------------|-------|
| **Forex** | EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, USDCAD, NZDUSD, EURGBP, EURJPY, GBPJPY | 10 |
| **Indices** | US30 (Dow), NAS100, US500 (S&P 500), GER40, UK100, JPN225 | 6 |
| **Commodities** | XAUUSD (Gold), XAGUSD (Silver), XBRUSD (Brent), XWTUSD (WTI Oil) | 4 |
| **Crypto** | BTCUSD, ETHUSD | 2 |
| **US Stocks** | AAPL, TSLA, NVDA, AMZN, MSFT, META, GOOGL, NFLX, AMD, JPM | 10 |

### Supported Timeframes (9)

| Timeframe | Code | Minutes | Use Case |
|-----------|------|---------|----------|
| 1 Minute | M1 | 1 | Scalping, tick analysis |
| 5 Minutes | M5 | 5 | Short-term signals |
| 15 Minutes | M15 | 15 | **Primary analysis** |
| 30 Minutes | M30 | 30 | Intraday structure |
| 1 Hour | H1 | 60 | **Primary analysis** |
| 4 Hours | H4 | 240 | **Primary analysis** |
| Daily | D1 | 1440 | **Primary analysis** |
| Weekly | W1 | 10080 | **Primary analysis** |
| Monthly | MN1 | 43200 | Long-term trend |

> Standard analysis timeframes used by all analysts: **M15, H1, H4, D1, W1**

---

## Data Sources & APIs

| Source | Type | Data Provided | Rate Limit | Status |
|--------|------|--------------|------------|--------|
| **MetaTrader 5** | Local Bridge | OHLCV, tick, order book, symbol info | Unlimited | Primary |
| **Yahoo Finance** | REST API | Historical prices, supplementary data | 30 req/min | Active |
| **Alpha Vantage** | REST API | Financial data, indicators | 5 req/min | Configurable |
| **FRED** | REST API | Economic indicators (GDP, CPI, rates) | 120 req/min | Active |
| **NewsAPI** | REST API | News articles for sentiment analysis | 100 req/day | Active |
| **Reddit** | OAuth API | Social sentiment data | Client rate | Configurable |
| **StockTwits** | REST API | Social sentiment, trending tickers | API key rate | Configurable |

### Graceful Degradation Chain

```
MT5 Live Data  →  Cached Data (L1/L2)  →  Yahoo Finance  →  GBM Simulation
```

---

## FastAPI Dashboard & REST API

### Web Dashboard (6 Pages)

| Page | URL | Description |
|------|-----|------------|
| **Dashboard** | `/` | System overview, account info, active scans, analyst count |
| **Recommendations** | `/recommendations` | Active recommendations with verdicts, scores, and targets |
| **Instruments** | `/instruments` | Instrument browser with metadata and session info |
| **Performance** | `/performance` | Win rates, equity curve, drawdown analytics, per-analyst stats |
| **System** | `/system` | Agent health, event log, scan status, data freshness |
| **Settings** | `/settings` | LLM provider configuration with hot-reload |

### REST API Endpoints (30+)

#### Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/recommendations` | List active recommendations (limit, status filter) |
| `GET` | `/api/v1/recommendations/best` | Top conviction picks (highest stars) |
| `GET` | `/api/v1/recommendations/history` | Historical recommendations (days, symbol) |
| `GET` | `/api/v1/recommendations/{rec_id}` | Specific recommendation details |
| `POST` | `/api/v1/recommendations/{rec_id}/override` | Manual verdict override |

#### Instruments

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/instruments` | List all instruments (asset_class filter) |
| `GET` | `/api/v1/instruments/{symbol}` | Instrument details and metadata |
| `GET` | `/api/v1/instruments/{symbol}/analysis` | Full multi-analyst analysis for symbol |

#### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/system/status` | System status summary |
| `GET` | `/api/v1/system/health` | Detailed health (CIO, EventBus, Scheduler, DataManager, MT5) |
| `GET` | `/api/v1/system/agents` | All agent statuses with health metrics |
| `POST` | `/api/v1/system/scan/trigger` | Manual scan trigger (scan_type, symbols) |
| `GET` | `/api/v1/system/event-log` | Event bus message history |

#### LLM Configuration

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/config/llm` | Current LLM provider settings |
| `POST` | `/api/v1/config/llm` | Save LLM settings (hot-reload, no restart) |
| `POST` | `/api/v1/config/llm/test/{provider}` | Test provider connectivity |

#### Performance

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/performance/summary` | Performance summary (time range) |
| `GET` | `/api/v1/performance/by-analyst` | Per-analyst accuracy and win rate |
| `GET` | `/api/v1/performance/by-asset` | Per-asset-class performance |
| `GET` | `/api/v1/performance/equity-curve` | Hypothetical equity curve data |

#### Macro

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/macro/overview` | Macro dashboard data |
| `GET` | `/api/v1/macro/calendar` | Economic calendar events |
| `GET` | `/api/v1/macro/central-banks` | Central bank tracker data |
| `GET` | `/api/v1/macro/risk-regime` | Current risk regime classification |

#### Correlations

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/correlations/matrix` | Cross-asset correlation matrix |
| `GET` | `/api/v1/correlations/divergences` | Active divergences between assets |
| `GET` | `/api/v1/correlations/lead-lag` | Lead-lag relationship data |

#### Scanner

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/scanner` | Full market scan across all instruments |
| `GET` | `/api/v1/scanner/filter` | Filtered scan (asset_class, verdict, min_stars) |
| `GET` | `/api/v1/scanner/heatmap` | Currency strength heatmap |

#### WebSocket

| Protocol | Endpoint | Description |
|----------|----------|-------------|
| `WS` | `/ws/recommendations` | Real-time recommendation stream |

---

## LLM Integration (4 Providers)

AI-powered narrative generation for every recommendation with automatic fallback chain:

```
Ollama (Local)  →  OpenAI (GPT-4)  →  Anthropic (Claude)  →  ZAI (Multi-Backend)
```

| Provider | Models | Backend | API Key Required |
|----------|--------|---------|-----------------|
| **Ollama** | LFM-2.5, Llama 3, Mistral, etc. | Local (localhost:11434) | No |
| **OpenAI** | GPT-4, GPT-4-turbo, GPT-4o, GPT-3.5-turbo | Cloud API | Yes |
| **Anthropic** | Claude 3 Opus, Claude 3.5 Sonnet, Claude 3 Haiku | Cloud API | Yes |
| **ZAI** | Zephyr via HuggingFace / Together / Fireworks / Replicate | Multi-cloud | Varies |

### What the AI Generates

| Output | Description |
|--------|-------------|
| **Recommendation Narrative** | Full trading rationale with analyst breakdown summary |
| **Market Summary** | Cross-market overview with key drivers |
| **Trade Idea** | Structured JSON: entry, SL, TP, risk management, rationale |

### Provider Configuration (Hot-Reload)

```yaml
llm:
  provider: "ollama"              # Primary provider
  model: "lfm2.5-thinking"
  temperature: 0.7
  max_tokens: 1000
  
  providers:
    ollama:
      base_url: "http://localhost:11434"
    openai:
      api_key: "sk-..."
      model: "gpt-4"
    anthropic:
      api_key: "sk-ant-..."
      model: "claude-3-sonnet"
    zai:
      backend: "huggingface"      # huggingface | together | fireworks | replicate
      api_key: "hf_..."
```

> Change providers via the Settings dashboard page or POST `/api/v1/config/llm` -- **no restart required**.

---

## Scan Scheduler

| Scan Type | Interval | Analysts | Symbols | Purpose |
|-----------|----------|----------|---------|---------|
| **PULSE** | 90 seconds | 2 (Market Structure, Cross-Asset) | 4 majors | Quick price monitoring |
| **STANDARD** | 15 minutes | 4 (Structure, Quant, Volatility, Sector) | All | Core analysis cycle |
| **DEEP** | 1 hour | All 10 | All | Full comprehensive pipeline |
| **STRATEGIC** | 24 hours | All 10 | All | Daily strategic review |
| **WEEKLY** | 7 days | All 10 | All | Monday full review |
| **EMERGENCY** | Manual | All 10 | Custom | On-demand trigger via API |

### Scan Execution

```
PULSE (90s)     → Quick check with 2 analysts, 4 major pairs
STANDARD (15m)  → 4 analysts, all instruments
DEEP (1h)       → Full 10-analyst pipeline, all instruments
STRATEGIC (24h) → Comprehensive review with all sub-agents
WEEKLY (7d)     → Monday strategic outlook
```

Manual trigger:
```bash
curl -X POST http://localhost:8000/api/v1/system/scan/trigger \
  -H "Content-Type: application/json" \
  -d '{"scan_type": "DEEP", "symbols": ["EURUSD", "XAUUSD"]}'
```

---

## Alert System

| Channel | Protocol | Min Conviction | Format | Config |
|---------|----------|---------------|--------|--------|
| **Telegram** | Bot API (HTML) | 3 stars | Rich HTML with verdict emojis | Bot token + Chat ID |
| **Email** | SMTP (TLS/587) | Configurable | HTML + plain text multipart | SMTP credentials |
| **Discord** | Webhook HTTP POST | 4 stars | JSON embed payload | Webhook URL |
| **Slack** | Webhook HTTP POST | 4 stars | JSON block payload | Webhook URL |
| **Custom** | HTTP POST + HMAC SHA-256 | Configurable | Signed JSON payload | Any URL |

### Alert Routing

| Alert Type | Routed To |
|-----------|-----------|
| `recommendation` | Telegram + Webhook (Discord/Slack) |
| `system` | Telegram + Email |
| `performance` | Email |
| `health` | Webhook |

### Alert Levels

| Level | When Triggered |
|-------|---------------|
| `INFO` | Routine notifications |
| `SUCCESS` | Recommendation targets hit |
| `WARNING` | Degraded performance, data issues |
| `ERROR` | Agent failures, connection issues |
| `CRITICAL` | System health emergencies |

---

## Data Pipeline

### MT5 Bridge (Thread-Safe)

| Feature | Details |
|---------|---------|
| Thread Safety | `threading.Lock()` singleton on all MT5 operations |
| Auto-Reconnect | 3 attempts, 5-second delay between retries |
| Symbol Normalization | Tries exact match, then suffixes: `.raw`, `m`, `.i`, `.pro`, `.std`, `_SB` |
| Data Validation | NaN detection, OHLC logic (H>=L, H>=O, H>=C), staleness check (5-min) |
| Multi-TF Fetch | Batch fetch all timeframes in single lock hold |
| Custom Exceptions | `MT5BridgeError`, `DataUnavailableError`, `DataCorruptError`, `DataStaleError` |

### Cache Manager (3 Layers)

| Layer | Backend | Max Size | Default TTL |
|-------|---------|----------|-------------|
| **L1** | In-memory LRU dict | 1,000 entries | Per data type (5s - 7d) |
| **L2** | Redis | Unlimited | 300 seconds |
| **L3** | PostgreSQL | Permanent | Persistent |

### Cache TTLs by Data Type

| Data Type | TTL |
|-----------|-----|
| Live prices | 5 seconds |
| Current bar | 30 seconds |
| Completed bars | 5 minutes |
| Volume profile | 15 minutes |
| Currency strength | 5 minutes |
| Indicator values | 5 minutes |
| News data | 2 minutes |
| Retail sentiment | 5 minutes |
| Economic data | 1 hour |
| COT data | 7 days |
| Macro indicators | 24 hours |
| Seasonality | 24 hours |
| Correlation matrix | 15 minutes |

---

## Results & Output Example

### Recommendation Output

```
╔══════════════════════════════════════════════════════════════════════╗
║  TITAN RECOMMENDATION                                               ║
║  REC-20260308-143022-EURUSD-a7b2                                   ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  Symbol: EURUSD          Asset: FOREX          Timeframe: H1         ║
║  Verdict: BULLISH        Conviction: ★★★★☆ (4/5)                    ║
║  Composite Score: +0.85  Confidence: 78%                             ║
║  Agreement: 7/10 bullish, 2/10 neutral, 1/10 bearish                ║
║  Distribution: UNIMODAL_BULLISH                                      ║
║  Direction: UP           Magnitude: MODERATE                         ║
║  Targets: [1.0895, 1.0945]    Invalidation: 1.0820                  ║
║  Session: LONDON (08:00-16:00 UTC)                                   ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  ANALYST VERDICTS:                                                   ║
║                                                                      ║
║  Market Structure (18%)  → BULLISH  (+0.85)  │ BOS confirmed, OB    ║
║  Quantitative  (14%)     → BULLISH  (+0.70)  │ RSI div, MACD cross  ║
║  Macro Strategy (13%)    → BULLISH  (+0.90)  │ ECB hawkish stance   ║
║  Sentiment     (11%)     → NEUTRAL  (+0.10)  │ Mixed retail pos.    ║
║  Cross-Asset   (10%)     → BULLISH  (+0.65)  │ DXY weakening        ║
║  Sector Rot.   (10%)     → BULLISH  (+0.55)  │ Risk-on flow         ║
║  Volatility    (8%)      → NEUTRAL  (+0.05)  │ Normal regime        ║
║  Seasonal      (6%)      → BULLISH  (+0.40)  │ EUR bullish March    ║
║  Geopolitical  (5%)      → NEUTRAL  ( 0.00)  │ No events            ║
║  Alt-Data      (5%)      → NEUTRAL  (-0.10)  │ Mixed signals        ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  SCENARIOS:                                                          ║
║  Bull  (30%) → Targets [1.0920, 1.0980] │ ECB surprise hike        ║
║  Base  (50%) → Targets [1.0895, 1.0945] │ Range continuation       ║
║  Bear  (20%) → Targets [1.0820, 1.0780] │ NFP miss                 ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  SYSTEM: 10/10 analysts │ 55/55 sub-agents healthy │ Scan: DEEP     ║
║  Version: TITAN_v1.0 │ Processing: 2.3s │ Freshness: 12s           ║
╚══════════════════════════════════════════════════════════════════════╝
```

### AI Narrative (Auto-Generated)

```
EURUSD presents a compelling long setup. Market structure confirms a bullish
break of structure on H4 with price retesting a validated order block at
1.0845. The ECB's hawkish stance and widening rate differential with the
Fed support further upside. 7 of 10 analysts agree on bullish bias with
the primary risk being tomorrow's NFP release.

Key Levels:
  Entry Zone:  1.0840 - 1.0860 (Order Block + FVG confluence)
  Stop Loss:   1.0820 (Below liquidity sweep low)
  Take Profit: 1.0895 (TP1) → 1.0945 (TP2)

Risk-Reward: 1:2.4
```

---

## Project Structure (138 Modules)

```
titan/
├── main.py                              # CLI entry point & startup orchestrator
│
├── web/
│   ├── app.py                           # FastAPI application (30+ endpoints)
│   ├── templates/                       # HTML dashboard pages (6 pages)
│   │   ├── dashboard.html
│   │   ├── recommendations.html
│   │   ├── instruments.html
│   │   ├── performance.html
│   │   ├── system.html
│   │   └── settings.html
│   └── static/                          # CSS, JS dashboard assets
│
├── core/
│   ├── cio.py                           # Chief Investment Officer (consensus engine)
│   ├── agent_framework.py               # SeniorAnalystBase + SubAgentBase
│   ├── scheduler.py                     # 5-type scan scheduler
│   ├── event_bus.py                     # Async pub/sub messaging
│   └── constants.py                     # All thresholds, weights, TTLs
│
├── analysts/
│   ├── market_structure/                # Analyst #1 (18%) - 6 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── order_block_detector.py
│   │       ├── fvg_detector.py
│   │       ├── liquidity_mapper.py
│   │       ├── structure_mapper.py
│   │       ├── premium_discount_killzone.py
│   │       └── wyckoff_detector.py
│   ├── quantitative/                    # Analyst #2 (14%) - 8 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── regime_detector.py       # HMM + Hurst + GARCH
│   │       ├── statistical_signals.py   # Z-score + Kalman Filter
│   │       ├── modern_indicators.py     # VWAP + Squeeze + WaveTrend
│   │       ├── lstm_predictor.py        # Deep Learning LSTM
│   │       ├── xgboost_classifier.py    # Gradient Boosting
│   │       ├── transformer_predictor.py # Temporal Fusion
│   │       ├── pattern_cnn.py           # CNN Pattern Recognition
│   │       └── anomaly_detector.py      # Autoencoder Anomaly
│   ├── macro_strategy/                  # Analyst #3 (13%) - 6 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── central_bank_tracker.py
│   │       ├── economic_calendar_analyzer.py
│   │       ├── interest_rate_analyzer.py
│   │       ├── inflation_monitor.py
│   │       ├── gdp_tracker.py
│   │       └── employment_analyzer.py
│   ├── sentiment_flow/                  # Analyst #4 (11%) - 6 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── cot_analyzer.py
│   │       ├── retail_sentiment_tracker.py
│   │       ├── news_sentiment_analyzer.py
│   │       ├── social_sentiment_tracker.py
│   │       ├── positioning_analyzer.py
│   │       └── flow_analyzer.py
│   ├── cross_asset/                     # Analyst #5 (10%) - 6 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── correlation_matrix_analyzer.py
│   │       ├── divergence_detector.py
│   │       ├── lead_lag_analyzer.py
│   │       ├── currency_strength_analyzer.py
│   │       ├── bond_equity_analyzer.py
│   │       └── commodity_fx_analyzer.py
│   ├── sector_rotation/                 # Analyst #6 (10%) - 5 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── sector_performance_tracker.py
│   │       ├── rotation_detector.py
│   │       ├── relative_strength_analyzer.py
│   │       ├── leaders_laggards_analyzer.py
│   │       └── style_rotation_analyzer.py
│   ├── volatility_regime/               # Analyst #7 (8%) - 5 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── atr_analyzer.py
│   │       ├── volatility_index_tracker.py
│   │       ├── squeeze_detector.py
│   │       ├── vol_clustering.py
│   │       └── regime_detector.py
│   ├── seasonal_cycles/                 # Analyst #8 (6%) - 4 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── seasonality_analyzer.py
│   │       ├── cycle_detector.py
│   │       ├── calendar_pattern_analyzer.py
│   │       └── monthly_seasonality_analyzer.py
│   ├── geopolitical/                    # Analyst #9 (5%) - 4 sub-agents
│   │   ├── analyst.py
│   │   └── sub_agents/
│   │       ├── geopolitical_risk_monitor.py
│   │       ├── trade_war_tracker.py
│   │       ├── sanctions_monitor.py
│   │       └── election_calendar_analyzer.py
│   └── alternative_data/               # Analyst #10 (5%) - 5 sub-agents
│       ├── analyst.py
│       └── sub_agents/
│           ├── satellite_data_analyzer.py
│           ├── credit_card_data_analyzer.py
│           ├── web_traffic_analyzer.py
│           ├── app_analytics_analyzer.py
│           └── supply_chain_analyzer.py
│
├── models/
│   ├── enums.py                         # Verdict, ScanType, AssetClass, Regime, etc.
│   ├── market_data.py                   # MarketData, Instrument, OHLCV, TickData
│   ├── recommendation.py                # Recommendation, AnalystReport, Scenarios
│   └── agent.py                         # SubAgentInput/Output models
│
├── ai/
│   ├── manager.py                       # AIManager (multi-provider routing)
│   ├── base.py                          # BaseAIProvider abstract class
│   ├── ollama_provider.py               # Ollama (local LLM, no API key)
│   ├── openai_provider.py               # OpenAI (GPT-4, GPT-4o)
│   ├── anthropic_provider.py            # Anthropic (Claude 3)
│   ├── zai_provider.py                  # ZAI (HuggingFace, Together, Fireworks)
│   └── narrative_generator.py           # AI narrative generation
│
├── data/
│   ├── bridge/
│   │   ├── mt5_bridge.py                # Thread-safe MT5 connector (singleton)
│   │   ├── data_manager.py              # Unified data access + GBM simulation
│   │   └── cache_manager.py             # L1 (memory) + L2 (Redis) cache
│   ├── apis/
│   │   ├── alpha_vantage.py             # Alpha Vantage financial data
│   │   ├── fred_api.py                  # FRED economic indicators
│   │   ├── yahoo_finance.py             # Yahoo Finance price data
│   │   ├── news_api.py                  # NewsAPI sentiment source
│   │   └── sentiment_api.py             # Reddit + StockTwits sentiment
│   └── database/                        # Database models and access layer
│
├── alerts/
│   ├── alert_manager.py                 # AlertManager (routing + history)
│   ├── telegram_notifier.py             # Telegram bot (HTML formatting)
│   ├── email_notifier.py                # SMTP email (HTML + plain text)
│   └── webhook_notifier.py              # Discord/Slack/custom (HMAC signed)
│
├── config/
│   ├── settings.yaml                    # Master system configuration
│   └── instruments.yaml                 # Instrument definitions & sessions
│
└── tests/
    └── test_all.py                      # Component tests
```

---

## Installation

### Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.10+ | Required |
| MetaTrader 5 | 5.0+ | Optional (falls back to simulated data) |
| Redis | 7.0+ | Optional (for L2 cache, falls back to L1 only) |
| PostgreSQL | 15+ | Optional (for L3 persistent storage) |

### Quick Start

```bash
# Clone the repository
git clone https://github.com/mahmoud20138/TITAN-Market-Intelligence.git
cd TITAN-Market-Intelligence

# Install dependencies
cd titan
pip install -r requirements.txt

# Start the system (with FastAPI dashboard)
python -m titan.web.app

# OR start headless (no dashboard)
python -m titan.main
```

The system will:
1. Connect to MT5 (or use simulated data if unavailable)
2. Initialize all 10 senior analysts and 55 sub-agents
3. Start CIO consensus engine
4. Launch scan scheduler (PULSE every 90s, STANDARD every 15m, DEEP every 1h)
5. Serve dashboard at **http://localhost:8000**
6. Stream recommendations via WebSocket at **ws://localhost:8000/ws/recommendations**

---

## Configuration

All configuration is in `config/settings.yaml`. Here's the complete reference:

### System Settings

```yaml
system:
  name: "TITAN Market Intelligence"
  version: "1.0.0"
  environment: "production"
  timezone: "UTC"
  logging:
    level: "INFO"
    format: "json"
    file: "logs/titan.log"
    rotation: "100 MB"
```

### Agent Settings

```yaml
agents:
  sub_agent:
    timeout: 10          # seconds per sub-agent
    max_retries: 3
  senior_analyst:
    timeout: 30          # seconds per senior analyst
    min_healthy: 0.5     # 50% sub-agents must be healthy
  cio:
    timeout: 60          # seconds for full CIO pipeline
    min_analysts: 7      # minimum analysts for recommendation
    penalty_factor: 0.2  # max confidence penalty for failures
```

### Data Sources

```yaml
data_sources:
  mt5:
    enabled: true
    login: 0
    password: ""
    server: ""
  yahoo_finance:
    enabled: true
    rate_limit: 30       # requests per minute
  alpha_vantage:
    enabled: false
    api_key: ""
    rate_limit: 5
  fred:
    enabled: true
    api_key: ""
    rate_limit: 120
  news_apis:
    newsapi:
      enabled: true
      api_key: ""
    reddit:
      enabled: false
      client_id: ""
      client_secret: ""
    stocktwits:
      enabled: false
      api_key: ""
```

### Alert Configuration

```yaml
alerts:
  telegram:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
    chat_id: "YOUR_CHAT_ID"
    min_conviction_stars: 3
  email:
    enabled: true
    smtp_host: "smtp.gmail.com"
    smtp_port: 587
    username: ""
    password: ""
    from_addr: ""
    to_addrs: []
  webhooks:
    discord:
      enabled: false
      url: ""
      min_conviction_stars: 4
    slack:
      enabled: false
      url: ""
      min_conviction_stars: 4
```

### LLM Configuration

```yaml
llm:
  provider: "ollama"         # ollama | openai | anthropic | zai
  model: "lfm2.5-thinking"
  temperature: 0.7
  max_tokens: 1000
  providers:
    ollama:
      base_url: "http://localhost:11434"
    openai:
      api_key: ""
      model: "gpt-4"
    anthropic:
      api_key: ""
      model: "claude-3-sonnet-20240229"
    zai:
      backend: "huggingface"  # huggingface | together | fireworks | replicate
      api_key: ""
      model: "HuggingFaceH4/zephyr-7b-beta"
```

---

## Usage

### Starting the System

```bash
# Start with full web dashboard
python -m titan.web.app

# Start headless (no web UI, CLI only)
python -m titan.main
```

### Triggering Manual Scans

```bash
# Deep scan on specific symbols
curl -X POST http://localhost:8000/api/v1/system/scan/trigger \
  -H "Content-Type: application/json" \
  -d '{"scan_type": "DEEP", "symbols": ["EURUSD", "XAUUSD"]}'

# Emergency scan
curl -X POST http://localhost:8000/api/v1/system/scan/trigger \
  -H "Content-Type: application/json" \
  -d '{"scan_type": "EMERGENCY", "symbols": ["BTCUSD"]}'
```

### Querying Recommendations

```bash
# Get all active recommendations
curl http://localhost:8000/api/v1/recommendations

# Get best conviction picks
curl http://localhost:8000/api/v1/recommendations/best

# Get analysis for a specific symbol
curl http://localhost:8000/api/v1/instruments/EURUSD/analysis

# Filter scanner results
curl "http://localhost:8000/api/v1/scanner/filter?asset_class=FOREX&min_stars=4"
```

### WebSocket Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/recommendations');
ws.onmessage = (event) => {
  const recommendation = JSON.parse(event.data);
  console.log(`${recommendation.symbol}: ${recommendation.recommendation} (${recommendation.conviction_stars} stars)`);
};
```

### Changing LLM Provider (Hot-Reload)

```bash
# Switch to OpenAI
curl -X POST http://localhost:8000/api/v1/config/llm \
  -H "Content-Type: application/json" \
  -d '{"provider": "openai", "model": "gpt-4"}'

# Test provider connectivity
curl -X POST http://localhost:8000/api/v1/config/llm/test/ollama
curl -X POST http://localhost:8000/api/v1/config/llm/test/openai
```

---

## Tech Stack

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/FastAPI-0.104+-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img src="https://img.shields.io/badge/NumPy-1.26+-013243?style=for-the-badge&logo=numpy&logoColor=white">
  <img src="https://img.shields.io/badge/Pandas-2.1+-150458?style=for-the-badge&logo=pandas&logoColor=white">
  <img src="https://img.shields.io/badge/scikit--learn-1.3+-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white">
  <img src="https://img.shields.io/badge/XGBoost-2.0+-1F77B4?style=for-the-badge">
  <img src="https://img.shields.io/badge/Redis-7.0+-DC382D?style=for-the-badge&logo=redis&logoColor=white">
  <img src="https://img.shields.io/badge/PostgreSQL-15+-4169E1?style=for-the-badge&logo=postgresql&logoColor=white">
  <img src="https://img.shields.io/badge/WebSocket-Live-FF6C37?style=for-the-badge&logo=websocket&logoColor=white">
</p>

| Category | Technologies |
|----------|-------------|
| **Backend** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 |
| **Data** | NumPy, Pandas, SciPy, scikit-learn, MetaTrader5 |
| **ML/AI** | XGBoost, TensorFlow (LSTM/CNN/Autoencoder), PyTorch (Transformer) |
| **Database** | PostgreSQL (asyncpg), Redis |
| **APIs** | aiohttp, httpx, yfinance, fredapi |
| **Alerts** | python-telegram-bot, aiosmtplib |
| **Frontend** | Jinja2, HTML/CSS/JS, WebSocket |
| **Scheduling** | APScheduler |
| **Logging** | structlog, JSON logging |
| **Testing** | pytest, pytest-asyncio, pytest-cov |

---

## Roadmap

- [x] 10 Senior Analysts with 55 Sub-Agents
- [x] CIO Consensus Engine with weighted fusion
- [x] 9 ML Models (LSTM, Transformer, CNN, XGBoost, HMM, GARCH, Kalman, Autoencoder, Hurst)
- [x] FastAPI Dashboard with 6 pages and 30+ REST endpoints
- [x] WebSocket real-time streaming
- [x] 4 LLM Providers (Ollama, OpenAI, Anthropic, ZAI)
- [x] Multi-channel alerts (Telegram, Email, Discord, Slack)
- [x] MetaTrader 5 integration with thread-safe bridge
- [x] 3-layer cache (Memory + Redis + PostgreSQL)
- [x] Graceful degradation and error resilience
- [ ] Web UI dashboard with interactive charts (Chart.js / D3.js)
- [ ] Backtesting engine with historical performance validation
- [ ] Auto-trading execution via MT5
- [ ] Portfolio risk management module
- [ ] Docker / Docker Compose deployment
- [ ] Mobile-responsive dashboard (PWA)
- [ ] Multi-language narrative support
- [ ] Plugin system for custom analysts/sub-agents
- [ ] Real-time correlation heatmap visualization
- [ ] Performance benchmarking suite

---

## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

### Quick Start

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Contribution Ideas

| Area | Ideas |
|------|-------|
| New Analysts | Add new analyst types (e.g., Options Flow, Earnings, Technical Patterns) |
| ML Models | Add new sub-agents with different ML architectures |
| Data Sources | Integrate new APIs (Bloomberg, Refinitiv, CoinGecko) |
| Dashboard | Improve HTML/CSS, add Chart.js visualizations |
| Alerts | Add new notification channels (WhatsApp, SMS) |
| Testing | Expand test coverage, add integration tests |
| Docs | Improve documentation, add tutorials, API examples |

### Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/TITAN-Market-Intelligence.git
cd TITAN-Market-Intelligence

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
cd titan
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Start development server
python -m titan.web.app
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

| Resource | Description |
|----------|-------------|
| [FastAPI](https://fastapi.tiangolo.com/) | Modern, fast web framework for building APIs |
| [MetaTrader5](https://www.metaquotes.net/en/metatrader5) | Professional trading platform and data source |
| [scikit-learn](https://scikit-learn.org/) | Machine learning library for predictive analytics |
| [XGBoost](https://xgboost.readthedocs.io/) | Optimized distributed gradient boosting library |
| [Ollama](https://ollama.ai/) | Run LLMs locally for AI narrative generation |
| [python-telegram-bot](https://python-telegram-bot.org/) | Telegram Bot API wrapper |
| [structlog](https://www.structlog.org/) | Structured logging for production systems |

---

## Connect

<p align="center">
  <a href="https://github.com/mahmoud20138"><img src="https://img.shields.io/badge/GitHub-mahmoud20138-181717?style=for-the-badge&logo=github" alt="GitHub"></a>
</p>

<p align="center">
  <strong>Built with passion by <a href="https://github.com/mahmoud20138">Mahmoud</a></strong><br>
  <sub>If you find TITAN useful, please consider giving it a star! It helps others discover the project.</sub>
</p>

<p align="center">
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/stargazers">
    <img src="https://img.shields.io/github/stars/mahmoud20138/TITAN-Market-Intelligence?style=social" alt="Star this repo">
  </a>
  <a href="https://github.com/mahmoud20138/TITAN-Market-Intelligence/issues">
    <img src="https://img.shields.io/github/issues/mahmoud20138/TITAN-Market-Intelligence?style=social" alt="Issues">
  </a>
</p>

---

<p align="center">
  <sub>Disclaimer: This software is for educational and research purposes only. It is not financial advice. 
  Always do your own research and consult with a qualified financial advisor before making trading decisions.</sub>
</p>
