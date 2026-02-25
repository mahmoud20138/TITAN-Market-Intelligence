"""
TITAN MARKET INTELLIGENCE - News API
Financial news aggregation.
"""

import logging
import aiohttp
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta


class NewsAPI:
    """
    News API client for financial news.

    Supports multiple sources:
        - NewsAPI.org
        - Finnhub
        - Custom RSS feeds
    """

    def __init__(self, api_key: str = None, config: dict = None):
        self.api_key = api_key or "news_api_key"
        self.config = config or {}
        self.logger = logging.getLogger("news_api")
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

    async def get_financial_news(
        self,
        query: str = "forex OR markets OR trading",
        sources: str = None,
        days: int = 1,
        page_size: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get financial news articles.

        Args:
            query: Search query
            sources: Comma-separated news sources
            days: Lookback period
            page_size: Number of articles
        """
        session = await self._get_session()

        from_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")

        params = {
            "q": query,
            "from": from_date,
            "sortBy": "publishedAt",
            "pageSize": page_size,
            "apiKey": self.api_key,
        }

        if sources:
            params["sources"] = sources

        url = "https://newsapi.org/v2/everything"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_articles(data)
                else:
                    self.logger.error(f"News API error: {response.status}")
                    return []

        except Exception as e:
            self.logger.error(f"News API error: {e}")
            return []

    async def get_market_headlines(self) -> List[Dict[str, Any]]:
        """Get top market headlines."""
        session = await self._get_session()

        params = {
            "category": "business",
            "country": "us",
            "pageSize": 10,
            "apiKey": self.api_key,
        }

        url = "https://newsapi.org/v2/top-headlines"

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_articles(data)
                return []

        except Exception as e:
            self.logger.error(f"Headlines error: {e}")
            return []

    async def get_symbol_news(self, symbol: str) -> List[Dict[str, Any]]:
        """Get news for a specific symbol."""
        # Map symbols to search terms
        symbol_map = {
            "EURUSD": "euro dollar forex EURUSD",
            "GBPUSD": "pound sterling dollar forex GBPUSD",
            "USDJPY": "dollar yen forex USDJPY",
            "XAUUSD": "gold price XAUUSD",
        }

        query = symbol_map.get(symbol, symbol)
        return await self.get_financial_news(query=query, days=3)

    def _parse_articles(self, data: dict) -> List[Dict[str, Any]]:
        """Parse News API response."""
        articles = data.get("articles", [])

        parsed = []
        for article in articles:
            parsed.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "source": article.get("source", {}).get("name"),
                "author": article.get("author"),
                "url": article.get("url"),
                "published_at": article.get("publishedAt"),
                "image_url": article.get("urlToImage"),
            })

        return parsed


# Singleton
_news_api: Optional[NewsAPI] = None


def get_news_api(api_key: str = None, config: dict = None) -> NewsAPI:
    """Get News API singleton."""
    global _news_api
    if _news_api is None:
        _news_api = NewsAPI(api_key, config)
    return _news_api
