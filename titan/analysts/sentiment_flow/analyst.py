"""
TITAN MARKET INTELLIGENCE - Sentiment Flow Analyst (Senior Analyst #4)
Market sentiment, positioning, and crowd behavior analysis.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import (
    AnalystReport,
    Verdict,
)
from .sub_agents.cot_analyzer import COTAnalyzer
from .sub_agents.retail_sentiment import RetailSentimentTracker
from .sub_agents.news_sentiment import NewsSentimentAnalyzer
from .sub_agents.social_sentiment import SocialSentimentTracker
from .sub_agents.positioning_analyzer import PositioningAnalyzer
from .sub_agents.flow_analyzer import FlowAnalyzer


class SentimentFlowAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #4: Sentiment Flow
    Philosophy: "The crowd is usually wrong at extremes"

    Manages 6 sub-agents:
        1. COT Analyzer - Commitment of Traders positioning
        2. Retail Sentiment Tracker - Retail positioning (contrarian)
        3. News Sentiment Analyzer - News tone and impact
        4. Social Sentiment Tracker - Twitter, Reddit sentiment
        5. Positioning Analyzer - Overall market positioning
        6. Flow Analyzer - Order flow and money flow

    Weight: 11% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "4"

    @property
    def analyst_name(self) -> str:
        return "SENTIMENT_FLOW"

    def __init__(self, config: Dict[str, Any] = None):
        """Initialize Sentiment Flow analyst with all sub-agents."""
        super().__init__()

        self.config = config or {}

        # Initialize all 6 sub-agents
        self.cot_analyzer = COTAnalyzer(self.config.get("cot", {}))
        self.retail_sentiment = RetailSentimentTracker(self.config.get("retail", {}))
        self.news_sentiment = NewsSentimentAnalyzer(self.config.get("news", {}))
        self.social_sentiment = SocialSentimentTracker(self.config.get("social", {}))
        self.positioning_analyzer = PositioningAnalyzer(self.config.get("positioning", {}))
        self.flow_analyzer = FlowAnalyzer(self.config.get("flow", {}))

    def _get_sub_agents(self):
        """Return list of all sub-agent instances."""
        return [
            self.cot_analyzer,
            self.retail_sentiment,
            self.news_sentiment,
            self.social_sentiment,
            self.positioning_analyzer,
            self.flow_analyzer,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """
        Synthesize sentiment sub-agent outputs.

        Contrarian approach:
            - Extreme retail bullish = contrarian bearish signal
            - Extreme commercial short = contrarian bullish signal
            - News euphoria = warning sign
        """
        cot_output = sub_outputs.get("cot_analyzer")
        retail_output = sub_outputs.get("retail_sentiment")
        news_output = sub_outputs.get("news_sentiment")
        social_output = sub_outputs.get("social_sentiment")
        positioning_output = sub_outputs.get("positioning_analyzer")
        flow_output = sub_outputs.get("flow_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []
        contrarian_signals = 0

        # COT analysis (commercial positioning is contrarian)
        if cot_output:
            commercial_net = self._get(cot_output, "commercial_net", 0)
            speculative_net = self._get(cot_output, "speculative_net", 0)

            # Commercial extreme positioning (contrarian)
            if self._get(cot_output, "commercial_extreme") == "SHORT":
                bullish_score += 2
                contrarian_signals += 1
                key_findings.append("Commercial extreme short (contrarian bullish)")
            elif self._get(cot_output, "commercial_extreme") == "LONG":
                bearish_score += 2
                contrarian_signals += 1
                key_findings.append("Commercial extreme long (contrarian bearish)")

            # Speculative crowding
            if self._get(cot_output, "speculative_crowding") == "EXTREME_LONG":
                bearish_score += 1
                key_findings.append("Speculative crowding long (bearish)")
            elif self._get(cot_output, "speculative_crowding") == "EXTREME_SHORT":
                bullish_score += 1
                key_findings.append("Speculative crowding short (bullish)")

        # Retail sentiment (contrarian)
        if retail_output:
            retail_long_pct = self._get(retail_output, "long_percentage", 50)
            retail_sentiment = self._get(retail_output, "sentiment", "NEUTRAL")

            if retail_long_pct > 75:
                bearish_score += 2
                contrarian_signals += 1
                key_findings.append(f"Extreme retail bullish ({retail_long_pct:.0f}% long - contrarian bearish)")
            elif retail_long_pct < 25:
                bullish_score += 2
                contrarian_signals += 1
                key_findings.append(f"Extreme retail bearish ({retail_long_pct:.0f}% long - contrarian bullish)")

        # News sentiment
        if news_output:
            news_tone = self._get(news_output, "overall_tone", "NEUTRAL")
            news_impact = self._get(news_output, "impact_score", 0)

            if news_tone == "EUPHORIC":
                bearish_score += 1
                key_findings.append("News euphoria detected (caution)")
            elif news_tone == "PANIC":
                bullish_score += 1
                key_findings.append("News panic (potential bottom)")

        # Social sentiment
        if social_output:
            social_score = self._get(social_output, "sentiment_score", 0)
            viral_bullish = self._get(social_output, "viral_bullish_posts", 0)

            if social_score > 0.7:
                bearish_score += 0.5
                key_findings.append("Social media extreme bullish sentiment")
            elif social_score < -0.7:
                bullish_score += 0.5
                key_findings.append("Social media extreme bearish sentiment")

        # Positioning analysis
        if positioning_output:
            positioning = self._get(positioning_output, "overall_positioning", "NEUTRAL")
            positioning_score = self._get(positioning_output, "positioning_score", 0)

            if positioning == "EXTREME_LONG":
                bearish_score += 1.5
                key_findings.append(f"Market extreme long positioning ({positioning_score:.1f})")
            elif positioning == "EXTREME_SHORT":
                bullish_score += 1.5
                key_findings.append(f"Market extreme short positioning ({positioning_score:.1f})")

        # Flow analysis
        if flow_output:
            smart_money_flow = self._get(flow_output, "smart_money_flow", "NEUTRAL")
            dumb_money_flow = self._get(flow_output, "retail_flow", "NEUTRAL")

            if smart_money_flow == "BUYING":
                bullish_score += 1
                key_findings.append("Smart money buying detected")
            elif smart_money_flow == "SELLING":
                bearish_score += 1
                key_findings.append("Smart money selling detected")

        # Calculate verdict
        score_diff = bullish_score - bearish_score

        if score_diff > 2.5:
            verdict = Verdict.STRONG_BULLISH
            confidence = 0.80
        elif score_diff > 1.0:
            verdict = Verdict.BULLISH
            confidence = 0.70
        elif score_diff < -2.5:
            verdict = Verdict.STRONG_BEARISH
            confidence = 0.80
        elif score_diff < -1.0:
            verdict = Verdict.BEARISH
            confidence = 0.70
        else:
            verdict = Verdict.NEUTRAL
            confidence = 0.50

        # Boost confidence if multiple contrarian signals align
        if contrarian_signals >= 2:
            confidence = min(0.90, confidence + 0.10)
            key_findings.append(f"Multiple contrarian signals ({contrarian_signals}) aligning")

        return AnalystReport(
            analyst=self.analyst_id,
            analyst_name=self.analyst_name,
            timestamp="",
            symbol="",
            verdict=verdict,
            confidence=confidence,
            sub_agent_coverage="6/6",
            key_findings=key_findings,
            sub_agent_health={
                "cot_analyzer": "OK" if cot_output else "SKIPPED",
                "retail_sentiment": "OK" if retail_output else "SKIPPED",
                "news_sentiment": "OK" if news_output else "SKIPPED",
                "social_sentiment": "OK" if social_output else "SKIPPED",
                "positioning_analyzer": "OK" if positioning_output else "SKIPPED",
                "flow_analyzer": "OK" if flow_output else "SKIPPED",
            },
            timeframe_bias={
                "H4": self._get_tf_bias(bullish_score, bearish_score),
                "D1": self._get_tf_bias(bullish_score, bearish_score),
            },
            additional_data={
                "contrarian_signals": contrarian_signals,
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
            },
        )

    def _get_tf_bias(self, bullish: float, bearish: float) -> str:
        """Determine timeframe bias from scores."""
        if bullish > bearish + 1:
            return "BULLISH"
        elif bearish > bullish + 1:
            return "BEARISH"
        return "NEUTRAL"
