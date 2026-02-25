"""
TITAN MARKET INTELLIGENCE - FRED API
Federal Reserve Economic Data.
"""

import logging
import aiohttp
from typing import Optional, Dict, Any, List
from datetime import datetime


class FREDAPI:
    """
    FRED API client for economic data.

    Provides:
        - Economic indicators
        - Interest rates
        - Inflation data
        - GDP data
    """

    BASE_URL = "https://api.stlouisfed.org/fred"

    # Common series IDs
    SERIES = {
        "FED_FUNDS": "FEDFUNDS",  # Federal Funds Rate
        "DGS10": "DGS10",  # 10-Year Treasury Yield
        "DGS2": "DGS2",  # 2-Year Treasury Yield
        "T10Y2Y": "T10Y2Y",  # 10Y-2Y Yield Spread
        "CPI": "CPIAUCSL",  # Consumer Price Index
        "CORE_CPI": "CPILFESL",  # Core CPI
        "PCE": "PCEPI",  # PCE Price Index
        "UNEMPLOYMENT": "UNRATE",  # Unemployment Rate
        "GDP": "GDP",  # GDP
        "INDPRO": "INDPRO",  # Industrial Production
        "VIX": "VIXCLS",  # VIX Index
    }

    def __init__(self, api_key: str = None, config: dict = None):
        self.api_key = api_key or "fred_api_key"  # Replace with actual key
        self.config = config or {}
        self.logger = logging.getLogger("fred_api")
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

    async def get_series(
        self,
        series_id: str,
        observation_start: str = None,
        observation_end: str = None
    ) -> Dict[str, Any]:
        """
        Get economic series data.

        Args:
            series_id: FRED series ID
            observation_start: Start date (YYYY-MM-DD)
            observation_end: End date (YYYY-MM-DD)
        """
        session = await self._get_session()

        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
        }

        if observation_start:
            params["observation_start"] = observation_start
        if observation_end:
            params["observation_end"] = observation_end

        url = f"{self.BASE_URL}/series/observations"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_observations(data)
                else:
                    self.logger.error(f"FRED API error: {response.status}")
                    return {}

        except Exception as e:
            self.logger.error(f"FRED API error: {e}")
            return {}

    async def get_series_info(self, series_id: str) -> Dict[str, Any]:
        """Get series metadata."""
        session = await self._get_session()

        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
        }

        url = f"{self.BASE_URL}/series"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    series = data.get("seriess", [{}])[0]
                    return {
                        "id": series.get("id"),
                        "title": series.get("title"),
                        "units": series.get("units"),
                        "frequency": series.get("frequency"),
                        "last_updated": series.get("last_updated"),
                    }
                return {}

        except Exception as e:
            self.logger.error(f"FRED series info error: {e}")
            return {}

    async def get_latest_value(self, series_id: str) -> Optional[float]:
        """Get the latest value for a series."""
        data = await self.get_series(series_id)

        if data and "observations" in data:
            observations = data["observations"]
            if observations:
                # Get latest non-null value
                for obs in reversed(observations):
                    if obs.get("value") and obs["value"] != ".":
                        try:
                            return float(obs["value"])
                        except ValueError:
                            continue

        return None

    async def get_yield_curve(self) -> Dict[str, Any]:
        """Get current yield curve data."""
        yields = {}
        series = {
            "1M": "DGS1MO",
            "3M": "DGS3MO",
            "6M": "DGS6MO",
            "1Y": "DGS1",
            "2Y": "DGS2",
            "5Y": "DGS5",
            "10Y": "DGS10",
            "30Y": "DGS30",
        }

        for name, series_id in series.items():
            value = await self.get_latest_value(series_id)
            yields[name] = value

        return yields

    async def get_key_indicators(self) -> Dict[str, Any]:
        """Get key economic indicators."""
        indicators = {}

        for name, series_id in self.SERIES.items():
            value = await self.get_latest_value(series_id)
            indicators[name] = value

        return indicators

    def _parse_observations(self, data: dict) -> Dict[str, Any]:
        """Parse FRED observations response."""
        return {
            "series_id": data.get("series_id"),
            "observations": data.get("observations", []),
        }


# Singleton
_fred_api: Optional[FREDAPI] = None


def get_fred_api(api_key: str = None, config: dict = None) -> FREDAPI:
    """Get FRED API singleton."""
    global _fred_api
    if _fred_api is None:
        _fred_api = FREDAPI(api_key, config)
    return _fred_api
