"""
TITAN MARKET INTELLIGENCE - Yahoo Finance API
Market data from Yahoo Finance.
"""

import logging
import aiohttp
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio


class YahooFinanceAPI:
    """
    Yahoo Finance API client for market data.

    Provides:
        - Historical price data
        - Real-time quotes
        - Market summary
    """

    BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart"

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.logger = logging.getLogger("yahoo_finance")
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def get_historical_data(
        self,
        symbol: str,
        interval: str = "1h",
        range_period: str = "1mo"
    ) -> Dict[str, Any]:
        """
        Get historical price data.

        Args:
            symbol: Stock/forex symbol (e.g., "EURUSD=X" for forex)
            interval: Data interval (1m, 5m, 15m, 1h, 1d, 1wk, 1mo)
            range_period: Data range (1d, 5d, 1mo, 3mo, 6mo, 1y, 5y)

        Returns:
            Historical OHLCV data
        """
        session = await self._get_session()

        params = {
            "interval": interval,
            "range": range_period,
            "includePrePost": "false",
        }

        url = f"{self.BASE_URL}/{symbol}"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_chart_data(data)
                else:
                    self.logger.error(f"Yahoo API error: {response.status}")
                    return {}

        except Exception as e:
            self.logger.error(f"Yahoo Finance API error: {e}")
            return {}

    def _parse_chart_data(self, data: dict) -> Dict[str, Any]:
        """Parse Yahoo Finance chart response."""
        try:
            result = data.get("chart", {}).get("result", [{}])[0]
            meta = result.get("meta", {})
            timestamp = result.get("timestamp", [])
            indicators = result.get("indicators", {}).get("quote", [{}])[0]

            return {
                "symbol": meta.get("symbol"),
                "currency": meta.get("currency"),
                "exchange": meta.get("exchangeName"),
                "timestamps": timestamp,
                "open": indicators.get("open", []),
                "high": indicators.get("high", []),
                "low": indicators.get("low", []),
                "close": indicators.get("close", []),
                "volume": indicators.get("volume", []),
            }
        except Exception as e:
            self.logger.error(f"Error parsing Yahoo data: {e}")
            return {}

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get real-time quote for a symbol."""
        session = await self._get_session()

        url = f"{self.BASE_URL}/{symbol}"
        params = {"interval": "1m", "range": "1d"}

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    meta = data.get("chart", {}).get("result", [{}])[0].get("meta", {})
                    return {
                        "symbol": meta.get("symbol"),
                        "price": meta.get("regularMarketPrice"),
                        "change": meta.get("regularMarketPrice", 0) - meta.get("previousClose", 0),
                        "change_pct": ((meta.get("regularMarketPrice", 0) - meta.get("previousClose", 1)) /
                                       meta.get("previousClose", 1) * 100) if meta.get("previousClose") else 0,
                        "volume": meta.get("regularMarketVolume"),
                        "previous_close": meta.get("previousClose"),
                    }
                return {}

        except Exception as e:
            self.logger.error(f"Quote error: {e}")
            return {}

    async def get_market_summary(self) -> List[Dict[str, Any]]:
        """Get market summary for major indices."""
        symbols = ["^GSPC", "^DJI", "^IXIC", "^VIX"]  # S&P 500, Dow, Nasdaq, VIX

        results = []
        for symbol in symbols:
            quote = await self.get_quote(symbol)
            if quote:
                results.append(quote)
            await asyncio.sleep(0.1)  # Rate limiting

        return results


# Singleton
_yahoo_api: Optional[YahooFinanceAPI] = None


def get_yahoo_api(config: dict = None) -> YahooFinanceAPI:
    """Get Yahoo Finance API singleton."""
    global _yahoo_api
    if _yahoo_api is None:
        _yahoo_api = YahooFinanceAPI(config)
    return _yahoo_api
