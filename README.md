# TITAN Market Intelligence

**10-Analyst Multi-Agent AI System -- 47 Sub-Agents -- Real-Time Consensus Engine -- MetaTrader 5**

A production-grade multi-agent market intelligence system that runs 10 specialist senior analysts (each with 4-8 sub-agents, 47+ total) in parallel, fuses their verdicts through a weighted consensus algorithm, and delivers conviction-scored recommendations via a FastAPI dashboard with WebSocket streaming, multi-channel alerts (Telegram, Email, Discord), and AI-generated trading narratives. Supports Forex, Indices, Commodities, Crypto, and US Stocks across 25+ instruments.

---

## Architecture

```
                         +------------------+
                         |     FastAPI      |
                         |  REST + WebSocket|
                         |  6 Page Dashboard|
                         +--------+---------+
                                  |
                         +--------+---------+
                         |       CIO        |
                         | Chief Investment |
                         | Officer (Fusion) |
                         +--------+---------+
                                  |
                    +-------------+-------------+
                    |         Event Bus          |
                    |     (Async Pub/Sub)        |
                    +-------------+-------------+
                                  |
          +-------+-------+-------+-------+-------+
          |       |       |       |       |       |
     +----+--+ +--+---+ +-+----+ +--+--+ +--+---+...  (10 Analysts)
     |Struct | |Quant | |Macro | |Sent | |Cross |
     |0.18w  | |0.14w | |0.13w | |0.11w| |0.10w |
     +---+---+ +--+---+ +--+---+ +--+--+ +--+---+
         |        |        |        |        |
     [6 subs] [5 subs] [6 subs] [4 subs] [4 subs]  ... (47+ Sub-Agents)
         |        |        |        |        |
         +--------+--------+--------+--------+
                         |
              +----------+----------+
              |    Data Manager     |
              | MT5 → Cache → Sim  |
              +---------------------+
```

### Data Flow

```
MT5 OHLCV (M1/M5/M15/H1/H4/D1/W1)  or  Simulated GBM Data
        |
        v
  DataManager (Cache → MT5 → Simulation fallback)
        |
        v
  10 Senior Analysts (parallel, async)
    └── 47+ Sub-Agents (concurrent, 10s timeout each)
        |
        v
  CIO Consensus Fusion (weighted scores, conflict detection)
        |
        v
  Recommendation (verdict, conviction 1-5 stars, composite score)
        |
        +--→ FastAPI Dashboard (REST + WebSocket)
        +--→ Alert Manager (Telegram, Email, Discord, Slack)
        +--→ AI Narrative (Ollama / OpenAI / Anthropic / ZAI)
        +--→ Event Bus (pub/sub to all agents)
```

---

## The 10 Senior Analysts

| # | Analyst | Weight | Sub-Agents | What It Analyzes |
|---|---------|--------|------------|-----------------|
| 1 | Market Structure | 18% | 7 | Order blocks, FVGs, liquidity sweeps, Wyckoff phases, volume profile, S/R |
| 2 | Quantitative | 14% | 5 | RSI, MACD, Stochastic, Bollinger Bands, ATR, volatility squeeze |
| 3 | Macro Strategy | 13% | 6 | Central bank policy, rate differentials, CPI/PPI, GDP, NFP, economic calendar |
| 4 | Sentiment & Flow | 11% | 4 | Retail sentiment, COT positioning, fund flows |
| 5 | Cross-Asset | 10% | 4 | Correlation matrix, divergences, lead-lag relationships |
| 6 | Sector Rotation | 10% | 4 | Sector strength, rotation patterns, relative strength |
| 7 | Volatility Regime | 8% | 4 | VIX analysis, volatility clustering, regime detection |
| 8 | Seasonal Cycles | 6% | 3 | Calendar anomalies, seasonal return patterns |
| 9 | Geopolitical | 5% | 3 | Event tracking, risk assessment, conflict impact |
| 10 | Alternative Data | 5% | 4 | Web traffic, app analytics, supply chain, credit card data |

Weights are regime-adaptive: trending markets boost Market Structure (1.4x), ranging markets boost Quantitative and Sentiment.

---

## Consensus Engine (CIO)

The Chief Investment Officer collects all 10 analyst reports and produces a final recommendation:

**Scoring:**
- Each analyst returns a `Verdict` (-2.0 to +2.0) with confidence (0-100%)
- CIO computes `composite_score` = weighted average of all verdicts
- Maps score to 7-level verdict scale

**Verdict Scale:**

| Score Range | Verdict | Stars |
|------------|---------|-------|
| > 1.2 | STRONG_BULLISH | 5 |
| 0.7 to 1.2 | BULLISH | 4 |
| 0.3 to 0.7 | LEAN_BULLISH | 3 |
| -0.3 to 0.3 | NEUTRAL | 2 |
| -0.7 to -0.3 | LEAN_BEARISH | 3 |
| -1.2 to -0.7 | BEARISH | 4 |
| < -1.2 | STRONG_BEARISH | 5 |

**Conflict Detection:**
- Detects bimodal distributions (analysts split bullish/bearish)
- Tracks agreement percentage (e.g., "7/10 bullish, 2/10 neutral, 1/10 bearish")
- Reduces conviction when analysts disagree

---

## Supported Instruments (25+)

| Category | Instruments |
|----------|------------|
| Forex | EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, USDCAD, NZDUSD |
| Indices | US30 (Dow), NAS100, US500 (S&P 500) |
| Commodities | XAUUSD (Gold), XAGUSD (Silver), XBRUSD (Oil) |
| Crypto | BTCUSD, ETHUSD |
| US Stocks | AAPL, TSLA, NVDA, AMZN, MSFT, META, GOOGL, NFLX, AMD, JPM |

---

## API & Dashboard

### Web Dashboard (FastAPI)

| Page | URL | Description |
|------|-----|------------|
| Dashboard | `/` | System overview, account info, active scans |
| Recommendations | `/recommendations` | Active recommendations with verdicts and scores |
| Instruments | `/instruments` | Instrument details and metadata |
| Performance | `/performance` | Win rates, equity curve, drawdown analytics |
| System | `/system` | Agent health, event log, scan status |
| Settings | `/settings` | LLM provider configuration UI |

### REST API Endpoints

**Recommendations:**
- `GET /api/v1/recommendations` -- List active recommendations
- `GET /api/v1/recommendations/best` -- Top conviction picks
- `GET /api/v1/recommendations/history` -- Historical recommendations
- `POST /api/v1/recommendations/{id}/override` -- Manual override

**Instruments:**
- `GET /api/v1/instruments` -- List all instruments
- `GET /api/v1/instruments/{symbol}/analysis` -- Full analysis for symbol

**System:**
- `GET /api/v1/system/health` -- Detailed health (CIO, EventBus, Scheduler, MT5, analysts)
- `GET /api/v1/system/agents` -- List all agents with status
- `POST /api/v1/system/scan/trigger` -- Trigger manual scan

**LLM Configuration:**
- `GET /api/v1/config/llm` -- Current LLM settings
- `POST /api/v1/config/llm` -- Save LLM settings
- `POST /api/v1/config/llm/test/{provider}` -- Test provider connectivity

**WebSocket:**
- `WS /ws/recommendations` -- Real-time recommendation stream

---

## LLM Integration (4 Providers)

AI-powered narrative generation for recommendations:

| Provider | Models | Use Case |
|----------|--------|----------|
| Ollama | LFM-2.5, Llama, Mistral, etc. | Local/private, no API key needed |
| OpenAI | GPT-4, GPT-4o, GPT-3.5-turbo | Cloud, highest quality narratives |
| Anthropic | Claude 3 Opus, Sonnet, Haiku | Cloud, strong reasoning |
| ZAI | Zephyr (HuggingFace, Together, Fireworks) | Alternative cloud providers |

The `NarrativeGenerator` produces:
- Trading rationale for each recommendation
- Market summary narratives
- Detailed trade ideas with entry/SL/TP reasoning

Configurable via dashboard Settings page or `config/settings.yaml`.

---

## Scan Scheduler

| Scan Type | Interval | Purpose |
|-----------|----------|---------|
| PULSE | 90 seconds | Quick price update scans |
| STANDARD | 15 minutes | Moderate analysis, core analysts |
| DEEP | 1 hour | Full 10-analyst pipeline |
| STRATEGIC | 24 hours | Comprehensive all-instrument review |
| WEEKLY | 7 days | Long-term strategic outlook |

Manual scans can be triggered via `POST /api/v1/system/scan/trigger`.

---

## Alert System

Multi-channel notification routing:

| Channel | Configuration | Alert Types |
|---------|--------------|-------------|
| Telegram | Bot token + chat ID | Recommendations, system alerts |
| Email | SMTP credentials | Performance reports, system alerts |
| Discord/Slack | Webhook URL | Recommendations, health alerts |
| Custom Webhook | Any URL | All alert types |

Alerts are filtered by minimum conviction stars (default: 3).

---

## Data Pipeline

### MT5 Bridge (Thread-Safe)
- Singleton pattern with `threading.Lock()` for all operations
- Automatic symbol name normalization (broker-specific mapping)
- Data validation: NaN detection, OHLC logic checks, timestamp freshness
- Numpy arrays with structured dtype for efficient computation

### Cache Manager (Multi-Level)
- **L1**: In-memory cache (fastest, limited size)
- **L2**: Redis cache (persistent, shared)
- Configurable TTLs per data type (5s for live prices, 300s for bars, 900s for volume profile)

### Graceful Degradation
- If MT5 unavailable: falls back to Geometric Brownian Motion simulation
- If LLM unavailable: skips narrative generation, recommendations still work
- If alerts fail: logged but don't block analysis pipeline

---

## Installation

### Prerequisites

- Python 3.10+
- MetaTrader 5 terminal (optional -- falls back to simulated data)
- Redis (optional -- for L2 cache)

### Setup

```bash
cd titan
pip install -r requirements.txt
```

### Configuration

1. Edit `config/settings.yaml`:
   ```yaml
   llm:
     provider: "ollama"           # ollama, openai, anthropic, zai
     model: "lfm2.5-thinking"
   data_sources:
     mt5:
       enabled: true              # false to use simulated data
   alerts:
     telegram:
       enabled: true
       bot_token: "YOUR_TOKEN"
       chat_id: "YOUR_CHAT_ID"
   ```

2. For MT5: ensure terminal is running and credentials are configured in settings.

3. For LLM narratives: configure your preferred provider (Ollama runs locally with no API key).

---

## Usage

```bash
# Start with FastAPI dashboard
python -m titan.web.app

# Start headless (no dashboard)
python -m titan.main
```

The system will:
1. Connect to MT5 (or use simulated data)
2. Initialize all 10 senior analysts and 47+ sub-agents
3. Start CIO consensus engine
4. Launch scan scheduler (PULSE every 90s, STANDARD every 15m)
5. Serve dashboard at `http://localhost:8000`
6. Stream recommendations via WebSocket

---

## Results & Output

### Recommendation Example

```
RECOMMENDATION: REC-20260308-143022-EURUSD-a7b2
  Symbol: EURUSD | Verdict: BULLISH | Conviction: 4/5 stars
  Composite Score: +0.85 | Confidence: 78%
  Agreement: 7/10 bullish, 2/10 neutral, 1/10 bearish
  Distribution: UNIMODAL_BULLISH
  Direction: UP | Magnitude: MODERATE
  Targets: [1.0895, 1.0945] | Invalidation: 1.0820

  Analyst Verdicts:
    Market Structure (18%): BULLISH  (0.85) -- BOS confirmed, OB support
    Quantitative (14%):     BULLISH  (0.70) -- RSI divergence, MACD cross
    Macro Strategy (13%):   BULLISH  (0.90) -- ECB hawkish, rate differential
    Sentiment (11%):        NEUTRAL  (0.10) -- Mixed retail positioning
    Cross-Asset (10%):      BULLISH  (0.65) -- DXY weakening
    ...
```

### AI Narrative (Optional)

```
EURUSD presents a compelling long setup. Market structure confirms a bullish
break of structure on H4 with price retesting a validated order block at
1.0845. The ECB's hawkish stance and widening rate differential with the
Fed support further upside. 7 of 10 analysts agree on bullish bias with
the primary risk being tomorrow's NFP release.
```

---

## Project Structure

```
titan/
  main.py                          # CLI entry point
  web/
    app.py                         # FastAPI application (REST + WebSocket)
    templates/                     # HTML dashboard pages
    static/                        # CSS, JS assets
  core/
    cio.py                         # Chief Investment Officer (consensus)
    agent_framework.py             # SeniorAnalystBase + SubAgentBase
    scheduler.py                   # Scan scheduler (5 scan types)
    event_bus.py                   # Async pub/sub messaging
    constants.py                   # Thresholds, weights, timeouts
  analysts/
    market_structure/              # Analyst #1 (18%) - OBs, FVGs, Wyckoff
    quantitative/                  # Analyst #2 (14%) - RSI, MACD, ATR
    macro_strategy/                # Analyst #3 (13%) - Rates, CPI, GDP
    sentiment_flow/                # Analyst #4 (11%) - COT, retail, funds
    cross_asset/                   # Analyst #5 (10%) - Correlations
    sector_rotation/               # Analyst #6 (10%) - Sector strength
    volatility_regime/             # Analyst #7 (8%)  - VIX, regime
    seasonal_cycles/               # Analyst #8 (6%)  - Calendar patterns
    geopolitical/                  # Analyst #9 (5%)  - Event risk
    alternative_data/              # Analyst #10 (5%) - Alt data signals
  models/
    enums.py                       # Verdict, ScanType, AssetClass, etc.
    market_data.py                 # MarketData, Instrument, MarketContext
    recommendation.py              # Recommendation, AnalystReport
    agent.py                       # SubAgentInput/Output
  ai/
    manager.py                     # AIManager (multi-provider routing)
    base.py                        # BaseAIProvider abstract class
    ollama_provider.py             # Ollama (local LLM)
    openai_provider.py             # OpenAI (GPT-4)
    anthropic_provider.py          # Anthropic (Claude)
    zai_provider.py                # ZAI (HuggingFace, Together, etc.)
    narrative_generator.py         # AI narrative generation
  data/
    bridge/
      mt5_bridge.py                # Thread-safe MT5 connector
      data_manager.py              # Unified data access + simulation
      cache_manager.py             # L1/L2 caching
    apis/
      alpha_vantage.py             # Alpha Vantage API
      fred.py                      # FRED economic data
      yahoo_finance.py             # Yahoo Finance data
      news.py                      # News API
      sentiment.py                 # Sentiment data sources
    database/                      # Database models and access
  alerts/
    manager.py                     # AlertManager (routing + history)
    telegram.py                    # Telegram bot notifier
    email.py                       # SMTP email notifier
    webhook.py                     # Discord/Slack/custom webhooks
  config/
    settings.yaml                  # System configuration
    instruments.yaml               # Instrument definitions
  tests/
    test_all.py                    # Component tests
```
