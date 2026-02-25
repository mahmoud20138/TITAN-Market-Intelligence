"""
TITAN MARKET INTELLIGENCE - Main Entry Point
System startup and component initialization.
"""

import asyncio
import logging
import sys

from core.cio import get_cio, reset_cio
from core.scheduler import get_scheduler, reset_scheduler
from data.bridge import get_data_manager, reset_data_manager, MT5Bridge
from models.enums import ScanType


async def initialize_system() -> None:
    """Initialize all system components in correct order."""
    logger = logging.getLogger("titan")

    logger.info("=" * 60)
    logger.info("TITAN MARKET INTELLIGENCE v1.0 Starting")
    logger.info("=" * 60)

    # 1. Initialize MT5 Bridge (optional)
    logger.info("Initializing MT5 Bridge...")
    mt5_available = False
    try:
        mt5_bridge = MT5Bridge.get_instance()
        mt5_available = True
        logger.info("MT5 Bridge connected")
    except Exception as e:
        logger.warning(f"MT5 Bridge initialization failed: {e}")
        logger.warning("Continuing without MT5 - using simulated data mode")

    # 2. Load instrument metadata
    logger.info("Loading instrument metadata...")
    data_manager = get_data_manager()
    try:
        # Load configured instruments
        instruments = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
        await data_manager.load_instrument_metadata(instruments)
        logger.info(f"Loaded {len(instruments)} instruments")
    except Exception as e:
        logger.error(f"Instrument loading failed: {e}")

    # 4. Initialize senior analysts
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

    # 5. Initialize CIO with analysts
    logger.info("Initializing CIO...")
    cio = get_cio(analysts)
    logger.info(f"CIO initialized with {len(analysts)} analysts")

    # 6. Start CIO (this starts scheduler and event bus)
    logger.info("Starting CIO and all subsystems...")
    await cio.start()

    logger.info("=" * 60)
    logger.info("TITAN MARKET INTELLIGENCE initialization complete")
    logger.info("=" * 60)
    logger.info("System ready. Waiting for scan triggers...")

    # Keep main task running
    try:
        while True:
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        logger.info("Shutdown signal received")
    finally:
        # Cleanup
        logger.info("Shutting down...")
        await cio.stop()
        logger.info("Shutdown complete")


def setup_logging() -> None:
    """Configure structured logging."""
    import structlog
    import sys

    # Configure standard logging first
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
        stream=sys.stdout,
        force=True,
    )

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
    )


def main() -> int:
    """Main entry point."""
    # Configure logging first
    setup_logging()

    try:
        asyncio.run(initialize_system())
    except KeyboardInterrupt:
        logging.info("Interrupted by user")
        return 0
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
