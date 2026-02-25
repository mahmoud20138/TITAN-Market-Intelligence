"""
TITAN MARKET INTELLIGENCE - Narrative Generator
AI-powered narrative generation for recommendations.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseAIProvider, AIMessage, AIResponse
from .ollama_provider import OllamaProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .zai_provider import ZAIProvider
from .base import MockProvider


class NarrativeGenerator:
    """
    AI-powered narrative generator for recommendations.

    Generates:
        - Market analysis narratives
        - Trade rationale explanations
        - Risk assessments
        - Market summaries
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger("ai.narrative")

        # Initialize provider
        self.provider = self._init_provider()
        self.enabled = self.config.get("enabled", True)

    def _init_provider(self) -> BaseAIProvider:
        """Initialize AI provider based on config."""
        provider_name = self.config.get("provider", "ollama").lower()

        providers = {
            "ollama": OllamaProvider,
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            "zai": ZAIProvider,
            "zephyr": ZAIProvider,
            "mock": MockProvider,
        }

        provider_class = providers.get(provider_name, OllamaProvider)
        return provider_class(self.config)

    async def generate_recommendation_narrative(
        self,
        recommendation: Dict[str, Any],
        analyst_reports: List[Dict[str, Any]],
        market_context: Dict[str, Any],
    ) -> str:
        """
        Generate a narrative explanation for a recommendation.

        Args:
            recommendation: The final recommendation
            analyst_reports: List of analyst reports
            market_context: Current market context

        Returns:
            Generated narrative text
        """
        if not self.enabled:
            return self._generate_basic_narrative(recommendation)

        # Check provider availability
        if not await self.provider.is_available():
            self.logger.warning(f"AI provider {self.provider.provider_name} not available")
            return self._generate_basic_narrative(recommendation)

        # Build prompt
        prompt = self._build_narrative_prompt(recommendation, analyst_reports, market_context)

        try:
            response = await self.provider.chat(
                messages=[AIMessage(role="user", content=prompt)],
                temperature=0.7,
                max_tokens=1000,
            )
            return response.content
        except Exception as e:
            self.logger.error(f"Narrative generation failed: {e}")
            return self._generate_basic_narrative(recommendation)

    def _build_narrative_prompt(
        self,
        recommendation: Dict[str, Any],
        analyst_reports: List[Dict[str, Any]],
        market_context: Dict[str, Any],
    ) -> str:
        """Build the prompt for narrative generation."""
        symbol = recommendation.get("symbol", "UNKNOWN")
        verdict = recommendation.get("recommendaton", "NEUTRAL")
        conviction = recommendation.get("conviction_stars", 0)
        confidence = recommendation.get("confidence_pct", 0)
        agreement = recommendation.get("analyst_agreement", "")

        # Summarize analyst views
        analyst_summary = []
        for report in analyst_reports:
            analyst_name = report.get("analyst_name", report.get("analyst", "Unknown"))
            analyst_verdict = report.get("verdict", "NEUTRAL")
            analyst_conf = report.get("confidence", 0)
            key_finding = report.get("key_findings", [""])[0] if report.get("key_findings") else ""
            analyst_summary.append(f"- {analyst_name}: {analyst_verdict} ({analyst_conf:.0%}) - {key_finding}")

        prompt = f"""You are a senior market analyst. Generate a professional trading narrative for the following recommendation.

SYMBOL: {symbol}
VERDICT: {verdict}
CONVICTION: {"⭐" * conviction} ({conviction}/5 stars)
CONFIDENCE: {confidence}%
ANALYST AGREEMENT: {agreement}

ANALYST BREAKDOWN:
{chr(10).join(analyst_summary)}

MARKET CONTEXT:
- Current Price: {market_context.get('current_price', 'N/A')}
- Regime: {market_context.get('regime', 'Unknown')}
- Session: {market_context.get('session', 'Unknown')}

Generate a concise, professional narrative (2-3 paragraphs) explaining:
1. The rationale behind this recommendation
2. Key factors supporting the view
3. Main risks to consider

Be objective and professional. Avoid hype or excessive optimism/pessimism."""

        return prompt

    def _generate_basic_narrative(self, recommendation: Dict[str, Any]) -> str:
        """Generate a basic narrative without AI."""
        symbol = recommendation.get("symbol", "UNKNOWN")
        verdict = recommendation.get("recommendaton", "NEUTRAL")
        conviction = recommendation.get("conviction_stars", 0)
        agreement = recommendation.get("analyst_agreement", "")

        direction = "bullish" if "BULL" in verdict else "bearish" if "BEAR" in verdict else "neutral"

        return f"""Based on comprehensive analysis of {symbol}, the TITAN system generates a {verdict} recommendation with {conviction}-star conviction.

Analyst consensus shows {agreement}, indicating {"strong" if conviction >= 4 else "moderate"} agreement across analytical dimensions.

Key considerations include technical structure, quantitative signals, macro conditions, and market sentiment. Risk management is advised as market conditions can change rapidly."""

    async def generate_market_summary(
        self,
        market_data: Dict[str, Any],
        key_events: List[Dict[str, Any]],
    ) -> str:
        """Generate a market summary narrative."""
        if not self.enabled or not await self.provider.is_available():
            return "Market summary not available."

        prompt = f"""Generate a brief market summary based on the following data:

MARKET DATA:
{self._format_market_data(market_data)}

KEY EVENTS:
{self._format_events(key_events)}

Provide a 2-paragraph market summary highlighting key movements and themes."""

        try:
            response = await self.provider.chat(
                messages=[AIMessage(role="user", content=prompt)],
                temperature=0.7,
                max_tokens=500,
            )
            return response.content
        except Exception as e:
            self.logger.error(f"Market summary generation failed: {e}")
            return "Market summary generation failed."

    def _format_market_data(self, data: Dict[str, Any]) -> str:
        """Format market data for prompt."""
        lines = []
        for symbol, info in data.items():
            if isinstance(info, dict):
                price = info.get("price", "N/A")
                change = info.get("change_pct", 0)
                lines.append(f"- {symbol}: {price} ({change:+.2f}%)")
        return "\n".join(lines) if lines else "No data available"

    def _format_events(self, events: List[Dict[str, Any]]) -> str:
        """Format events for prompt."""
        if not events:
            return "No significant events"
        lines = []
        for event in events[:5]:
            lines.append(f"- {event.get('title', 'Unknown event')}")
        return "\n".join(lines)

    async def generate_trade_idea(
        self,
        symbol: str,
        direction: str,
        key_factors: List[str],
        risk_factors: List[str],
    ) -> Dict[str, Any]:
        """Generate a detailed trade idea."""
        if not self.enabled or not await self.provider.is_available():
            return {
                "rationale": "AI generation unavailable",
                "entry_strategy": "Manual analysis required",
                "risk_management": "Use standard risk parameters",
            }

        prompt = f"""Generate a trade idea for {symbol} with a {direction} bias.

KEY FACTORS SUPPORTING THIS VIEW:
{chr(10).join(f"- {f}" for f in key_factors)}

RISK FACTORS:
{chr(10).join(f"- {r}" for r in risk_factors)}

Provide a JSON response with:
1. rationale (2-3 sentences)
2. entry_strategy (1-2 sentences)
3. risk_management (1-2 sentences)

Respond ONLY with valid JSON, no markdown."""

        try:
            response = await self.provider.chat(
                messages=[AIMessage(role="user", content=prompt)],
                temperature=0.7,
                max_tokens=500,
            )

            # Try to parse JSON
            import json
            content = response.content.strip()
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]

            return json.loads(content)
        except Exception as e:
            self.logger.error(f"Trade idea generation failed: {e}")
            return {
                "rationale": f"{direction} bias on {symbol} based on provided factors",
                "entry_strategy": "Enter on pullbacks to key levels",
                "risk_management": "Risk 1-2% per trade with defined stop loss",
            }


# ═══ AI MANAGER ═══

class AIManager:
    """
    Central manager for AI operations.

    Handles provider selection, fallbacks, and configuration.
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger("ai.manager")

        # Initialize providers
        self.providers: Dict[str, BaseAIProvider] = {}
        self._init_providers()

        # Narrative generator
        self.narrative = NarrativeGenerator(self.config)

    def _init_providers(self):
        """Initialize all configured providers."""
        # Ollama (default local)
        if self.config.get("ollama", {}).get("enabled", True):
            self.providers["ollama"] = OllamaProvider(self.config.get("ollama", {}))

        # OpenAI
        if self.config.get("openai", {}).get("enabled", False):
            self.providers["openai"] = OpenAIProvider(self.config.get("openai", {}))

        # Anthropic
        if self.config.get("anthropic", {}).get("enabled", False):
            self.providers["anthropic"] = AnthropicProvider(self.config.get("anthropic", {}))

        # Z AI
        if self.config.get("zai", {}).get("enabled", False):
            self.providers["zai"] = ZAIProvider(self.config.get("zai", {}))

    async def get_available_provider(self) -> Optional[BaseAIProvider]:
        """Get first available provider."""
        priority = self.config.get("provider_priority", ["ollama", "openai", "anthropic", "zai"])

        for name in priority:
            if name in self.providers:
                if await self.providers[name].is_available():
                    return self.providers[name]

        return None

    async def chat(
        self,
        messages: List[AIMessage],
        provider: str = None,
        **kwargs
    ) -> AIResponse:
        """
        Send chat message using specified or best available provider.

        Args:
            messages: Chat messages
            provider: Specific provider to use (optional)
            **kwargs: Additional arguments for chat

        Returns:
            AI response
        """
        if provider and provider in self.providers:
            return await self.providers[provider].chat(messages, **kwargs)

        # Use best available
        prov = await self.get_available_provider()
        if prov:
            return await prov.chat(messages, **kwargs)

        raise Exception("No AI providers available")

    async def close_all(self):
        """Close all provider connections."""
        for provider in self.providers.values():
            if hasattr(provider, 'close'):
                await provider.close()


# Singleton
_ai_manager: Optional[AIManager] = None


def get_ai_manager(config: Dict[str, Any] = None) -> AIManager:
    """Get or create AI manager singleton."""
    global _ai_manager
    if _ai_manager is None:
        _ai_manager = AIManager(config)
    return _ai_manager


def get_narrative_generator(config: Dict[str, Any] = None) -> NarrativeGenerator:
    """Get narrative generator."""
    return get_ai_manager(config).narrative
