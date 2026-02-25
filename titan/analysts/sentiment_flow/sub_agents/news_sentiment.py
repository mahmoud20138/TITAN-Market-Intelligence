"""
TITAN MARKET INTELLIGENCE - News Sentiment Analyzer (Sub-Agent 4.3)
Analyzes financial news tone and market impact.
"""

import logging
from typing import Dict, Any, List

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class NewsItem(BaseModel):
    """Single news item."""
    title: str
    source: str
    sentiment: float = 0.0  # -1 to 1
    relevance: float = 0.0  # 0 to 1
    timestamp: str = ""


class NewsInput(BaseModel):
    """Input for News Sentiment Analyzer."""
    symbol: str
    news_items: List[NewsItem] = []


class NewsOutput(BaseModel):
    """Output from News Sentiment Analyzer."""
    overall_tone: str  # "EUPHORIC" | "POSITIVE" | "NEUTRAL" | "NEGATIVE" | "PANIC"
    sentiment_score: float  # -1 to 1
    impact_score: float  # 0 to 1
    headline_count: int
    key_themes: List[str] = []
    breaking_news: bool = False
    confidence: float = 0.5


class NewsSentimentAnalyzer(SubAgentBase[NewsInput, NewsOutput]):
    """
    Sub-Agent 4.3: News Sentiment Analyzer

    Analyzes financial news:
        - Sentiment scoring
        - Impact assessment
        - Key themes extraction
        - Breaking news detection

    News tone can indicate market extremes.
    """

    @property
    def agent_id(self) -> str:
        return "4.3_news_sentiment_analyzer"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

        # Keywords for sentiment
        self.bullish_keywords = [
            "rally", "surge", "soar", "jump", "gain", "rise",
            "bullish", "optimism", "strong", "beat", "upgrade"
        ]
        self.bearish_keywords = [
            "fall", "drop", "plunge", "crash", "decline", "sink",
            "bearish", "fear", "weak", "miss", "downgrade", "recession"
        ]
        self.euphoria_keywords = [
            "moon", "explode", "historic", "unprecedented", "euphoria"
        ]
        self.panic_keywords = [
            "panic", "crisis", "collapse", "catastrophe", "disaster"
        ]

    def _analyze(self, input_data: NewsInput) -> NewsOutput:
        """Analyze news sentiment for symbol."""
        symbol = input_data.symbol
        news_items = input_data.news_items

        if not news_items:
            # Return default if no news
            return NewsOutput(
                overall_tone="NEUTRAL",
                sentiment_score=0.0,
                impact_score=0.0,
                headline_count=0,
                confidence=0.3,
            )

        # Calculate aggregate sentiment
        total_sentiment = 0.0
        total_relevance = 0.0
        themes = []

        for item in news_items:
            sentiment = self._score_sentiment(item.title)
            relevance = item.relevance or 0.5
            total_sentiment += sentiment * relevance
            total_relevance += relevance

            # Extract themes
            words = item.title.lower().split()
            themes.extend([w for w in words if len(w) > 5])

        # Normalize
        if total_relevance > 0:
            avg_sentiment = total_sentiment / total_relevance
        else:
            avg_sentiment = 0.0

        # Determine tone
        if avg_sentiment > 0.7:
            tone = "EUPHORIC"
        elif avg_sentiment > 0.3:
            tone = "POSITIVE"
        elif avg_sentiment < -0.7:
            tone = "PANIC"
        elif avg_sentiment < -0.3:
            tone = "NEGATIVE"
        else:
            tone = "NEUTRAL"

        # Calculate impact
        impact = min(1.0, len(news_items) / 10)

        # Check for breaking news
        breaking = any(item.relevance > 0.9 for item in news_items)

        # Get unique themes
        unique_themes = list(set(themes))[:5]

        return NewsOutput(
            overall_tone=tone,
            sentiment_score=avg_sentiment,
            impact_score=impact,
            headline_count=len(news_items),
            key_themes=unique_themes,
            breaking_news=breaking,
            confidence=0.7 if len(news_items) > 3 else 0.5,
        )

    def _score_sentiment(self, text: str) -> float:
        """Score sentiment of text."""
        text_lower = text.lower()

        # Count keywords
        bullish_count = sum(1 for kw in self.bullish_keywords if kw in text_lower)
        bearish_count = sum(1 for kw in self.bearish_keywords if kw in text_lower)
        euphoria_count = sum(1 for kw in self.euphoria_keywords if kw in text_lower)
        panic_count = sum(1 for kw in self.panic_keywords if kw in text_lower)

        # Calculate score
        score = (bullish_count - bearish_count) * 0.3
        score += euphoria_count * 0.5
        score -= panic_count * 0.5

        return max(-1.0, min(1.0, score))
