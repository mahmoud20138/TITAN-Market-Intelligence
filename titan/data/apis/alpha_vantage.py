"""
TITAN MARKET INTELLIGENCE - Alpha Vantage API
Stock and forex data from Alpha Vantage.
"""

import logging
import aiohttp
from typing import Optional, Dict, Any
import asyncio
from datetime import datetime


class AlphaVantageAPI:
    """
    Alpha Vantage API client.

    Provides:
        - Forex data
        - Stock data
        - Technical indicators
        - Economic indicators
    """

    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: str = None, config: dict = None):
        self.api_key = api_key or "demo"  # Use demo key if not provided
        self.config = config or {}
        self.logger = logging.getLogger("alpha_vantage")
        self._session: Optional[aiohttp.ClientSession] = None
        self._rate_limit_delay = 0.5  # Alpha Vantage has rate limits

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

    async def _make_request(self, params: dict) -> Dict[str, Any]:
        """Make API request with rate limiting."""
        params["apikey"] = self.api_key
        session = await self._get_session()

        try:
            async with session.get(self.BASE_URL, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    await asyncio.sleep(self._rate_limit_delay)
                    return data
                else:
                    self.logger.error(f"Alpha Vantage error: {response.status}")
                    return {}

        except Exception as e:
            self.logger.error(f"Alpha Vantage API error: {e}")
            return {}

    async def get_forex_daily(
        self,
        from_symbol: str,
        to_symbol: str,
        outputsize: str = "compact"
    ) -> Dict[str, Any]:
        """
        Get daily forex data.

        Args:
            from_symbol: Base currency (e.g., "EUR")
            to_symbol: Quote currency (e.g., "USD")
            outputsize: "compact" (100 points) or "full"
        """
        params = {
            "function": "FX_DAILY",
            "from_symbol": from_symbol,
            "to_symbol": to_symbol,
            "outputsize": outputsize,
        }

        data = await self._make_request(params)
        return self._parse_time_series(data, "Time Series FX (Daily)")

    async def get_forex_intraday(
        self,
        from_symbol: str,
        to_symbol: str,
        interval: str = "60min"
    ) -> Dict[str, Any]:
        """Get intraday forex data."""
        params = {
            "function": "FX_INTRADAY",
            "from_symbol": from_symbol,
            "to_symbol": to_symbol,
            "interval": interval,
        }

        data = await self._make_request(params)
        key = f"Time Series FX (Intraday)"
        return self._parse_time_series(data, key)

    async def get_technical_indicator(
        self,
        symbol: str,
        indicator: str,
        interval: str = "daily",
        time_period: int = 14,
        series_type: str = "close"
    ) -> Dict[str, Any]:
        """
        Get technical indicator data.

        Args:
            symbol: Stock symbol
            indicator: RSI, MACD, BBANDS, SMA, EMA, etc.
            interval: Time interval
            time_period: Lookback period
            series_type: Price type (close, open, high, low)
        """
        params = {
            "function": indicator,
            "symbol": symbol,
            "interval": interval,
            "time_period": time_period,
            "series_type": series_type,
        }

        return await self._make_request(params)

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get real-time quote."""
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol,
        }

        data = await self._make_request(params)
        quote = data.get("Global Quote", {})

        return {
            "symbol": quote.get("01. symbol"),
            "price": float(quote.get("05. price", 0)),
            "change": float(quote.get("09. change", 0)),
            "change_pct": quote.get("10. change percent", "0%").strip("%"),
            "volume": int(quote.get("06. volume", 0)),
        }

    def _parse_time_series(self, data: dict, key: str) -> Dict[str, Any]:
        """Parse time series data."""
        time_series = data.get(key, {})

        if not time_series:
            return {}

        parsed = []
        for timestamp, values in time_series.items():
            parsed.append({
                "timestamp": timestamp,
                "open": float(values.get("1. open", 0)),
                "high": float(values.get("2. high", 0)),
                "low": float(values.get("3. low", 0)),
                "close": float(values.get("4. close", 0)),
            })

        # Sort by timestamp
        parsed.sort(key=lambda x: x["timestamp"])

        return {
            "symbol": data.get("Meta Data", {}).get("2. From Symbol", ""),
            "data": parsed,
        }


# Singleton
_alpha_vantage: Optional[AlphaVantageAPI] = None


def get_alpha_vantage(api_key: str = None, config: dict = None) -> AlphaVantageAPI:
    """Get Alpha Vantage API singleton."""
    global _alpha_vantage
    if _alpha_vantage is None:
        _alpha_vantage = AlphaVantageAPI(api_key, config)
    return _alpha_vantage
