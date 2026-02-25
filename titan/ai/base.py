"""
TITAN MARKET INTELLIGENCE - AI Provider Base Classes
Abstract base classes for AI providers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class AIProvider(str, Enum):
    """Supported AI providers."""
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    ZAI = "zai"
    LOCAL = "local"
    MOCK = "mock"


@dataclass
class AIMessage:
    """Chat message."""
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass
class AIResponse:
    """Response from AI provider."""
    content: str
    provider: str
    model: str
    tokens_used: int = 0
    latency_ms: int = 0
    finish_reason: str = "stop"
    raw_response: Optional[Dict[str, Any]] = None


class BaseAIProvider(ABC):
    """
    Abstract base class for AI providers.

    All providers must implement:
        - chat(): Send chat messages and get response
        - embed(): Get embeddings (optional)
        - is_available(): Check if provider is available
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.model = self.config.get("model", self.default_model)
        self.temperature = self.config.get("temperature", 0.7)
        self.max_tokens = self.config.get("max_tokens", 2000)
        self._logger = None

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider name."""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Default model for this provider."""
        pass

    @abstractmethod
    async def chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """
        Send chat messages and get response.

        Args:
            messages: List of chat messages
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            AIResponse with generated content
        """
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the provider is available."""
        pass

    async def embed(self, text: str) -> List[float]:
        """
        Get embeddings for text.

        Override this method if provider supports embeddings.
        """
        raise NotImplementedError(f"{self.provider_name} does not support embeddings")

    def _get_logger(self):
        """Lazy logger initialization."""
        if self._logger is None:
            import logging
            self._logger = logging.getLogger(f"ai.{self.provider_name}")
        return self._logger


class MockProvider(BaseAIProvider):
    """Mock provider for testing."""

    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def default_model(self) -> str:
        return "mock-model"

    async def chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        return AIResponse(
            content="This is a mock response for testing.",
            provider="mock",
            model="mock-model",
            tokens_used=10,
        )

    async def is_available(self) -> bool:
        return True
