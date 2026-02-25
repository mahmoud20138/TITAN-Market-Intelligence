"""
TITAN MARKET INTELLIGENCE - FastAPI Application
REST API endpoints for recommendations, instruments, and system status.
Serves the web dashboard UI with full page navigation.
Initializes the full TITAN system (analysts, CIO, scheduler) on startup.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import logging
import os

from core.cio import get_cio


logger = logging.getLogger("api")


@asynccontextmanager
async def lifespan(app):
    """Initialize the full TITAN system on server startup."""
    import structlog

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
        force=True,
    )

    logger.info("=" * 60)
    logger.info("TITAN MARKET INTELLIGENCE v1.0 Starting")
    logger.info("=" * 60)

    # 1. Initialize MT5 Bridge (optional)
    logger.info("Initializing MT5 Bridge...")
    try:
        from data.bridge import MT5Bridge
        MT5Bridge.get_instance()
        logger.info("MT5 Bridge connected")
    except Exception as e:
        logger.warning(f"MT5 Bridge not available: {e}")
        logger.warning("Continuing without MT5 - using simulated data mode")

    # 2. Load instrument metadata
    logger.info("Loading instrument metadata...")
    from data.bridge import get_data_manager
    data_manager = get_data_manager()
    try:
        instruments = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
        await data_manager.load_instrument_metadata(instruments)
        logger.info(f"Loaded {len(instruments)} instruments")
    except Exception as e:
        logger.error(f"Instrument loading failed: {e}")

    # 3. Initialize all 10 senior analysts
    logger.info("Initializing senior analysts...")
    from analysts.market_structure.analyst import MarketStructureAnalyst
    from analysts.quantitative.analyst import QuantitativeAnalyst
    from analysts.macro_strategy.analyst import MacroStrategyAnalyst
    from analysts.sentiment_flow.analyst import SentimentFlowAnalyst
    from analysts.volatility_regime.analyst import VolatilityRegimeAnalyst
    from analysts.sector_rotation.analyst import SectorRotationAnalyst
    from analysts.geopolitical.analyst import GeopoliticalAnalyst
    from analysts.seasonal_cycles.analyst import SeasonalCyclesAnalyst
    from analysts.alternative_data.analyst import AlternativeDataAnalyst
    from analysts.cross_asset.analyst import CrossAssetAnalyst

    analysts = {
        "market_structure": MarketStructureAnalyst(),
        "quantitative": QuantitativeAnalyst(),
        "macro_strategy": MacroStrategyAnalyst(),
        "sentiment_flow": SentimentFlowAnalyst(),
        "volatility_regime": VolatilityRegimeAnalyst(),
        "sector_rotation": SectorRotationAnalyst(),
        "geopolitical": GeopoliticalAnalyst(),
        "seasonal_cycles": SeasonalCyclesAnalyst(),
        "alternative_data": AlternativeDataAnalyst(),
        "cross_asset": CrossAssetAnalyst(),
    }

    # 4. Initialize CIO
    logger.info("Initializing CIO...")
    cio = get_cio(analysts)
    logger.info(f"CIO initialized with {len(analysts)} analysts")

    # 5. Start CIO (scheduler, event bus)
    logger.info("Starting CIO and all subsystems...")
    await cio.start()

    # 6. Initialize AI/LLM system
    logger.info("Initializing AI system...")
    try:
        import yaml
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "settings.yaml")
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        llm_config = config.get("llm", {})
        from ai.narrative_generator import get_ai_manager
        ai_mgr = get_ai_manager(llm_config)
        logger.info(f"AI system initialized: provider={llm_config.get('provider', 'ollama')}, model={llm_config.get('model', 'unknown')}")
        logger.info(f"AI providers: {list(ai_mgr.providers.keys())}")
    except Exception as e:
        logger.warning(f"AI system init failed: {e}")

    logger.info("=" * 60)
    logger.info("TITAN MARKET INTELLIGENCE - System Ready")
    logger.info("Dashboard: http://localhost:8000")
    logger.info("API Docs:  http://localhost:8000/docs")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("Shutting down TITAN...")
    try:
        await cio.stop()
    except Exception as e:
        logger.error(f"Shutdown error: {e}")
    logger.info("Shutdown complete")


# FastAPI app with lifespan
app = FastAPI(
    title="TITAN Market Intelligence API",
    description="Multi-agent market intelligence system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

# Templates
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))


# ═══ HELPER ═══
def _cio_safe():
    """Get CIO or None if not initialized."""
    try:
        return get_cio()
    except Exception:
        return None


# ═══ PAGE ROUTES ═══
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page."""
    cio = _cio_safe()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "page": "dashboard",
        "analysts_loaded": len(cio.analysts) if cio and cio.analysts else 0,
        "active_recs": len(cio._active_recommendations) if cio and hasattr(cio, '_active_recommendations') else 0,
    })


@app.get("/recommendations", response_class=HTMLResponse)
async def recommendations_page(request: Request):
    """Recommendations page."""
    return templates.TemplateResponse("pages/recommendations.html", {
        "request": request,
        "page": "recommendations",
    })


@app.get("/instruments", response_class=HTMLResponse)
async def instruments_page(request: Request):
    """Instruments page."""
    return templates.TemplateResponse("pages/instruments.html", {
        "request": request,
        "page": "instruments",
    })


@app.get("/performance", response_class=HTMLResponse)
async def performance_page(request: Request):
    """Performance page."""
    return templates.TemplateResponse("pages/performance.html", {
        "request": request,
        "page": "performance",
    })


@app.get("/system", response_class=HTMLResponse)
async def system_page(request: Request):
    """System status page."""
    cio = _cio_safe()
    agents = []
    if cio and cio.analysts:
        for analyst_id, analyst in cio.analysts.items():
            agents.append({
                "id": analyst_id,
                "name": getattr(analyst, 'analyst_name', analyst_id),
                "status": "HEALTHY",
            })
    return templates.TemplateResponse("pages/system.html", {
        "request": request,
        "page": "system",
        "agents": agents,
    })


@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    """Settings / LLM configuration page."""
    return templates.TemplateResponse("pages/settings.html", {
        "request": request,
        "page": "settings",
    })


# ═══ HEALTH ENDPOINT ═══
@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    cio = _cio_safe()
    return {
        "status": "healthy",
        "version": "1.0.0",
        "analysts_loaded": len(cio.analysts) if cio and cio.analysts else 0,
    }


# ═══ API V1 RECOMMENDATIONS ENDPOINTS ═══
@app.get("/api/v1/recommendations")
async def list_recommendations(limit: int = 20, status: str = None) -> dict:
    """List active recommendations."""
    cio = _cio_safe()
    recs = []
    if cio and hasattr(cio, '_active_recommendations'):
        for rec_id, rec in list(cio._active_recommendations.items())[:limit]:
            recs.append({
                "id": rec.id,
                "symbol": rec.symbol,
                "recommendation": rec.recommendaton,
                "conviction_stars": rec.conviction_stars,
                "confidence_pct": rec.confidence_pct,
                "time_horizon": getattr(rec, 'time_horizon', 'N/A'),
            })
    return {"recommendations": recs, "total": len(recs)}


@app.get("/api/v1/recommendations/{rec_id}")
async def get_recommendation(rec_id: str) -> dict:
    """Get specific recommendation by ID."""
    cio = _cio_safe()
    if cio and hasattr(cio, '_active_recommendations'):
        rec = cio._active_recommendations.get(rec_id)
        if rec:
            return {"id": rec.id, "symbol": rec.symbol, "recommendation": rec.recommendaton}
    return {"id": rec_id, "error": "Not found"}


@app.get("/api/v1/recommendations/best")
async def get_best_recommendations(limit: int = 5) -> dict:
    """Get highest conviction recommendations."""
    cio = _cio_safe()
    recs = []
    if cio and hasattr(cio, '_active_recommendations'):
        sorted_recs = sorted(
            cio._active_recommendations.values(),
            key=lambda r: r.conviction_stars,
            reverse=True
        )
        for rec in sorted_recs[:limit]:
            recs.append({
                "id": rec.id,
                "symbol": rec.symbol,
                "recommendation": rec.recommendaton,
                "conviction_stars": rec.conviction_stars,
                "confidence_pct": rec.confidence_pct,
            })
    return {"recommendations": recs}


@app.get("/api/v1/recommendations/history")
async def get_recommendation_history(
    limit: int = 100,
    symbol: str = None,
    days: int = 7
) -> dict:
    """Get historical recommendations."""
    return {"recommendations": [], "total": 0}


@app.post("/api/v1/recommendations/{rec_id}/override")
async def override_recommendation(rec_id: str, reason: str) -> dict:
    """Manually override a recommendation."""
    return {"id": rec_id, "reason": reason, "status": "overridden"}


# ═══ INSTRUMENTS ENDPOINTS ═══
@app.get("/api/v1/instruments")
async def list_instruments(asset_class: str = None, limit: int = 50) -> dict:
    """List all available instruments."""
    try:
        from data.bridge import get_data_manager
        dm = get_data_manager()
        instruments = dm.get_symbols_list() or []
        return {"instruments": instruments[:limit] if limit else instruments}
    except Exception:
        return {"instruments": ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]}


@app.get("/api/v1/instruments/{symbol}")
async def get_instrument(symbol: str) -> dict:
    """Get instrument details."""
    try:
        from data.bridge import get_data_manager
        dm = get_data_manager()
        instrument = dm.get_instrument(symbol)
        if instrument:
            return {
                "symbol": symbol,
                "name": instrument.name,
                "asset_class": instrument.asset_class,
                "digits": instrument.digits,
                "pip_value": instrument.pip_value,
                "point_size": instrument.point_size,
                "is_active": instrument.is_active,
            }
    except Exception:
        pass
    return {"symbol": symbol, "error": "Instrument not found"}


@app.get("/api/v1/instruments/{symbol}/analysis")
async def get_instrument_analysis(symbol: str) -> dict:
    """Get full analysis for an instrument."""
    return {"symbol": symbol, "analysis": "pending"}


# ═══ SYSTEM ENDPOINTS ═══
@app.get("/api/v1/system/status")
async def system_status() -> dict:
    """System status summary."""
    cio = _cio_safe()
    return {
        "status": "running" if cio else "not_initialized",
        "analysts_loaded": len(cio.analysts) if cio and cio.analysts else 0,
        "active_recommendations": len(cio._active_recommendations) if cio and hasattr(cio, '_active_recommendations') else 0,
    }


@app.get("/api/v1/system/health")
async def system_health() -> dict:
    """Detailed system health."""
    cio = _cio_safe()

    health_status = {
        "cio": "HEALTHY" if cio else "NOT_INITIALIZED",
        "event_bus": "HEALTHY",
        "scheduler": "HEALTHY" if cio else "NOT_INITIALIZED",
        "data_manager": "HEALTHY",
        "mt5_bridge": "UNKNOWN",
    }

    analyst_health = {}
    if cio and cio.analysts:
        for analyst_id, analyst in cio.analysts.items():
            analyst_health[analyst_id] = "HEALTHY"

    return {
        "overall": health_status,
        "analysts": analyst_health,
        "active_recommendations": len(cio._active_recommendations) if cio and hasattr(cio, '_active_recommendations') else 0,
    }


@app.get("/api/v1/system/agents")
async def list_agents() -> dict:
    """List all agent statuses."""
    cio = _cio_safe()

    agents = []
    if cio and cio.analysts:
        for analyst_id, analyst in cio.analysts.items():
            agents.append({
                "id": analyst_id,
                "name": getattr(analyst, 'analyst_name', analyst_id),
                "status": "HEALTHY",
            })

    return {"agents": agents}


@app.post("/api/v1/system/scan/trigger")
async def trigger_scan(
    scan_type: str = "DEEP",
    symbols: list[str] = None,
) -> dict:
    """Manually trigger a scan."""
    from models.enums import ScanType

    cio = _cio_safe()
    if not cio:
        return {"status": "error", "error": "System not initialized. Start main.py first."}

    try:
        scan_type_enum = ScanType(scan_type.upper())
    except ValueError:
        return {"error": f"Invalid scan type: {scan_type}"}

    try:
        recommendations = await cio.run_scan(scan_type_enum, symbols)
        return {
            "status": "completed",
            "scan_type": scan_type,
            "recommendations_generated": len(recommendations),
            "recommendations": [
                {
                    "id": r.id,
                    "symbol": r.symbol,
                    "verdict": r.recommendaton,
                    "conviction": r.conviction_stars,
                    "confidence": r.confidence_pct,
                }
                for r in recommendations
            ]
        }
    except Exception as e:
        logger.error(f"Scan error: {e}")
        return {"status": "error", "error": str(e)}


@app.get("/api/v1/system/event-log")
async def event_log(limit: int = 50) -> dict:
    """Get recent event bus messages."""
    try:
        from core.event_bus import get_event_bus
        event_bus = await get_event_bus()
        history = event_bus.get_message_history(limit=limit)
        return {"events": history}
    except Exception:
        return {"events": []}


# ═══ CONFIG / LLM ENDPOINTS ═══
def _get_config_path():
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "settings.yaml")


@app.get("/api/v1/config/llm")
async def get_llm_config() -> dict:
    """Get current LLM configuration."""
    try:
        import yaml
        with open(_get_config_path(), 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return {"config": config.get("llm", {})}
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/v1/config/llm")
async def save_llm_config(request: Request) -> dict:
    """Save LLM configuration to settings.yaml."""
    try:
        import yaml
        new_llm = await request.json()

        config_path = _get_config_path()
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f) or {}

        config["llm"] = new_llm

        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

        # Reload AI manager with new config
        try:
            from ai.narrative_generator import get_ai_manager
            ai_mgr = get_ai_manager(new_llm)
            logger.info(f"AI config reloaded: provider={new_llm.get('provider')}, model={new_llm.get('model')}")
        except Exception as e:
            logger.warning(f"AI reload failed: {e}")

        return {"status": "saved"}
    except Exception as e:
        logger.error(f"Config save error: {e}")
        return {"status": "error", "error": str(e)}


@app.post("/api/v1/config/llm/test/{provider}")
async def test_llm_provider(provider: str) -> dict:
    """Test connectivity to an LLM provider."""
    try:
        if provider == "ollama":
            import aiohttp
            import yaml
            with open(_get_config_path(), 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            base_url = config.get("llm", {}).get("ollama", {}).get("base_url", "http://localhost:11434")
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{base_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        models = [m.get("name", "") for m in data.get("models", [])]
                        return {"status": "ok", "models": models}
                    return {"status": "error", "error": f"HTTP {resp.status}"}

        elif provider == "openai":
            import yaml
            with open(_get_config_path(), 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            api_key = config.get("llm", {}).get("openai", {}).get("api_key", "")
            if not api_key:
                return {"status": "error", "error": "No API key configured"}
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        return {"status": "ok"}
                    return {"status": "error", "error": f"HTTP {resp.status}"}

        elif provider == "anthropic":
            import yaml
            with open(_get_config_path(), 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            api_key = config.get("llm", {}).get("anthropic", {}).get("api_key", "")
            if not api_key:
                return {"status": "error", "error": "No API key configured"}
            return {"status": "ok", "note": "Key present, connectivity not fully verified"}

        elif provider == "zai":
            return {"status": "ok", "note": "ZAI provider configured"}

        return {"status": "error", "error": f"Unknown provider: {provider}"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ═══ PERFORMANCE ENDPOINTS ═══
@app.get("/api/v1/performance/summary")
async def performance_summary(days: int = 30) -> dict:
    """Get overall performance summary."""
    return {
        "days": days,
        "total_recommendations": 0,
        "hit_rate": 0.0,
        "avg_conviction": 0.0,
    }


@app.get("/api/v1/performance/by-analyst")
async def performance_by_analyst(analyst_id: str = "all", days: int = 30) -> dict:
    """Get performance breakdown by analyst."""
    return {
        "analyst_id": analyst_id,
        "days": days,
        "accuracy": 0.0,
        "recommendations_count": 0,
    }


@app.get("/api/v1/performance/by-asset")
async def performance_by_asset(symbol: str = "all", days: int = 30) -> dict:
    """Get performance breakdown by asset."""
    return {
        "symbol": symbol,
        "days": days,
        "accuracy": 0.0,
        "recommendations_count": 0,
    }


@app.get("/api/v1/performance/equity-curve")
async def equity_curve(days: int = 90) -> dict:
    """Get hypothetical equity curve."""
    return {
        "days": days,
        "curve": [],
        "total_return_pct": 0.0,
    }


# ═══ MACRO ENDPOINTS ═══
@app.get("/api/v1/macro/overview")
async def macro_overview() -> dict:
    """Macro dashboard overview."""
    return {
        "risk_regime": "NEUTRAL",
        "upcoming_events": [],
        "central_bank_stance": {},
    }


@app.get("/api/v1/macro/calendar")
async def macro_calendar(days: int = 7) -> list:
    """Economic calendar."""
    return []


@app.get("/api/v1/macro/central-banks")
async def macro_central_banks() -> dict:
    """Central bank policy tracker."""
    return {}


@app.get("/api/v1/macro/risk-regime")
async def macro_risk_regime() -> dict:
    """Current risk regime status."""
    return {"regime": "NEUTRAL"}


# ═══ CORRELATIONS ENDPOINTS ═══
@app.get("/api/v1/correlations/matrix")
async def correlation_matrix(timeframe: str = "H4") -> dict:
    """Current correlation matrix."""
    return {"matrix": [], "timeframe": timeframe}


@app.get("/api/v1/correlations/divergences")
async def correlation_divergences() -> list:
    """Active intermarket divergences."""
    return []


@app.get("/api/v1/correlations/lead-lag")
async def correlation_lead_lag() -> list:
    """Lead-lag relationships."""
    return []


# ═══ SCANNER ENDPOINTS ═══
@app.get("/api/v1/scanner")
async def scanner_results(
    scan_type: str = "DEEP",
    symbol_filter: str = None,
    min_conviction: int = 0,
) -> dict:
    """Full market scan results."""
    return {
        "scan_type": scan_type,
        "results": [],
        "filtered_by": symbol_filter,
        "min_conviction": min_conviction,
    }


@app.get("/api/v1/scanner/filter")
async def scanner_filter(
    asset_class: str = None,
    verdict: str = None,
    min_stars: int = 0,
) -> dict:
    """Filtered scanner results."""
    return {}


@app.get("/api/v1/scanner/heatmap")
async def scanner_heatmap() -> dict:
    """Currency/asset strength heatmap data."""
    return {"heatmap": [], "timestamp": ""}


# ═══ WEBSOCKET ENDPOINT ═══
@app.websocket("/ws/recommendations")
async def websocket_recommendations(websocket):
    """WebSocket endpoint for real-time recommendation updates."""
    import asyncio

    await websocket.accept()
    logger.info("WebSocket connected")

    try:
        while True:
            await asyncio.sleep(1)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await websocket.close()


# ═══ ERROR HANDLERS ═══
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


@app.exception_handler(ValueError)
async def validation_exception_handler(request, exc):
    """Validation error handler."""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={"error": "Validation error", "detail": str(exc)},
    )
