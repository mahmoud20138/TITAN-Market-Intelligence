"""
TITAN MARKET INTELLIGENCE - Sentiment API
Social and sentiment data aggregation.
"""

import logging
import aiohttp
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import json


class SentimentAPI:
    """
    Sentiment API client for social media and sentiment data.

    Supports:
        - Twitter/X sentiment
        - Reddit sentiment
        - Fear & Greed Index
        - Retail sentiment
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.logger = logging.getLogger("sentiment_api")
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

    async def get_fear_greed_index(self) -> Dict[str, Any]:
        """Get CNN Fear & Greed Index."""
        session = await self._get_session()

        try:
            async with session.get("https://api.alternative.me/fng/") as response:
                if response.status == 200:
                    data = await response.json()
                    fng_data = data.get("data", [{}])[0]
                    return {
                        "value": int(fng_data.get("value", 50)),
                        "classification": fng_data.get("value_classification", "Neutral"),
                        "timestamp": fng_data.get("timestamp"),
                    }
                return {}

        except Exception as e:
            self.logger.error(f"Fear & Greed error: {e}")
            return {}

    async def get_reddit_sentiment(
        self,
        subreddit: str = "Forex",
        limit: int = 25
    ) -> Dict[str, Any]:
        """
        Get Reddit sentiment for a subreddit.

        Args:
            subreddit: Subreddit name
            limit: Number of posts to analyze
        """
        session = await self._get_session()

        url = f"https://www.reddit.com/r/{subreddit}/hot.json"
        headers = {"User-Agent": "TITAN-Market-Intelligence/1.0"}

        try:
            async with session.get(url, headers=headers, params={"limit": limit}) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_reddit(data)
                return {}

        except Exception as e:
            self.logger.error(f"Reddit error: {e}")
            return {}

    def _parse_reddit(self, data: dict) -> Dict[str, Any]:
        """Parse Reddit API response."""
        posts = data.get("data", {}).get("children", [])

        titles = []
        total_score = 0
        bullish_keywords = ["bullish", "buy", "long", "up", "moon", "pump"]
        bearish_keywords = ["bearish", "sell", "short", "down", "dump", "crash"]

        bullish_count = 0
        bearish_count = 0

        for post in posts:
            post_data = post.get("data", {})
            title = post_data.get("title", "").lower()
            titles.append(title)
            total_score += post_data.get("score", 0)

            if any(kw in title for kw in bullish_keywords):
                bullish_count += 1
            if any(kw in title for kw in bearish_keywords):
                bearish_count += 1

        total = bullish_count + bearish_count
        sentiment_score = (bullish_count - bearish_count) / max(total, 1)

        return {
            "post_count": len(posts),
            "avg_score": total_score / max(len(posts), 1),
            "sentiment_score": sentiment_score,
            "bullish_posts": bullish_count,
            "bearish_posts": bearish_count,
            "sentiment": "BULLISH" if sentiment_score > 0.1 else "BEARISH" if sentiment_score < -0.1 else "NEUTRAL",
        }

    async def get_twitter_sentiment(self, symbol: str) -> Dict[str, Any]:
        """
        Get Twitter sentiment for a symbol.

        Note: Requires Twitter API access for full functionality.
        """
        # Placeholder - would integrate with Twitter API v2
        return {
            "symbol": symbol,
            "sentiment_score": 0.0,
            "tweet_count": 0,
            "sentiment": "NEUTRAL",
        }

    async def get_aggregate_sentiment(self, symbol: str) -> Dict[str, Any]:
        """Get aggregate sentiment from all sources."""
        fear_greed = await self.get_fear_greed_index()
        reddit = await self.get_reddit_sentiment()

        # Combine scores
        scores = []

        if fear_greed.get("value"):
            # Normalize Fear & Greed to -1 to 1
            fg_score = (fear_greed["value"] - 50) / 50
            scores.append(fg_score)

        if reddit.get("sentiment_score"):
            scores.append(reddit["sentiment_score"])

        aggregate = sum(scores) / len(scores) if scores else 0

        return {
            "symbol": symbol,
            "aggregate_score": aggregate,
            "sentiment": "BULLISH" if aggregate > 0.2 else "BEARISH" if aggregate < -0.2 else "NEUTRAL",
            "fear_greed": fear_greed,
            "reddit": reddit,
        }


# Singleton
_sentiment_api: Optional[SentimentAPI] = None


def get_sentiment_api(config: dict = None) -> SentimentAPI:
    """Get Sentiment API singleton."""
    global _sentiment_api
    if _sentiment_api is None:
        _sentiment_api = SentimentAPI(config)
    return _sentiment_api
