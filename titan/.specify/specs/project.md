# TITAN Market Intelligence - Project Specification

## Overview

TITAN Market Intelligence is a multi-agent AI-powered trading analysis system that generates high-conviction market recommendations by synthesizing insights from 10 specialized senior analysts.

## Architecture

### Core Components

1. **CIO (Chief Intelligence Officer)**
   - Master orchestrator that fuses analyst reports into recommendations
   - Manages adaptive weights and conflict resolution
   - Coordinates scanning schedules

2. **10 Senior Analysts**
   - Market Structure (Swing Points, BOS, FVG, Liquidity)
   - Quantitative (RSI, MACD, Bollinger, ATR)
   - Macro Strategy (Central Banks, Economic Calendar)
   - Sentiment Flow (COT, News, Social)
   - Volatility Regime (VIX, ATR-Based, Historical)
   - Sector Rotation (Correlations, Strength)
   - Geopolitical (Risk Events, Trade Wars)
   - Seasonal Cycles (Day-of-Week, Month-of-Year)
   - Alternative Data (Unusual Options, Dark Pools)
   - Cross Asset (Correlations, Lead-Lag)

3. **Data Layer**
   - MT5 Bridge (Real-time market data)
   - Data Manager (Multi-layer cache: L1 Memory, L2 Redis, L3 PostgreSQL)

4. **AI/LLM System**
   - Ollama (Local LLM - Default)
   - OpenAI (GPT-4)
   - Anthropic (Claude)
   - ZAI (HuggingFace/Together/Fireworks)

### Data Flow

```
MT5 Terminal → MT5Bridge → DataManager → Senior Analysts → CIO → Recommendations → Web UI
```

## Key Files

| Path | Purpose |
|------|---------|
| `web/app.py` | FastAPI application with all routes |
| `core/cio.py` | CIO orchestrator |
| `data/bridge/mt5_bridge.py` | MT5 connection |
| `data/bridge/data_manager.py` | Data caching layer |
| `config/settings.yaml` | All configuration |
| `analysts/*/analyst.py` | Senior analyst implementations |

## API Endpoints

### Pages
- `GET /` - Dashboard
- `GET /recommendations` - Recommendations list
- `GET /instruments` - Instrument grid
- `GET /performance` - Performance stats
- `GET /system` - System health
- `GET /settings` - LLM configuration

### API v1
- `GET/POST /api/v1/recommendations` - List/get recommendations
- `POST /api/v1/system/scan/trigger` - Trigger scans
- `GET/POST /api/v1/config/llm` - LLM configuration

## Scan Types

| Type | Analysts | Interval | Purpose |
|------|----------|----------|---------|
| PULSE | 2 | 90s | Quick update |
| STANDARD | 4 | 15min | Regular analysis |
| DEEP | 10 | 1hr | Full analysis |
| STRATEGIC | 10 | 24hr | Weight recalibration |
| WEEKLY | 10 | Weekly | Full review |

## Configuration

Edit `config/settings.yaml` to configure:
- LLM providers (Ollama, OpenAI, Anthropic, ZAI)
- Scan schedules
- Alert channels (Telegram, Email, Discord, Slack)
- Instruments to analyze

## Running

```bash
cd titan
python -m uvicorn web.app:app --host 0.0.0.0 --port 8000 --reload
```

Dashboard: http://localhost:8000
API Docs: http://localhost:8000/docs
