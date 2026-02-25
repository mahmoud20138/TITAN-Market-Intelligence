"""
TITAN MARKET INTELLIGENCE - OpenAI Provider
GPT-4, GPT-3.5, and other OpenAI models.
"""

import aiohttp
import logging
from typing import List, Optional, Dict, Any

from .base import BaseAIProvider, AIMessage, AIResponse


class OpenAIProvider(BaseAIProvider):
    """
    OpenAI AI Provider.

    Supports:
        - GPT-4, GPT-4-turbo
        - GPT-3.5-turbo
        - GPT-4o
    """

    API_URL = "https://api.openai.com/v1/chat/completions"

    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def default_model(self) -> str:
        return "gpt-4"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.api_key = self.config.get("api_key", "")
        self.organization = self.config.get("organization")
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=120)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """Send chat request to OpenAI."""
        import time
        start_time = time.time()

        if not self.api_key:
            raise ValueError("OpenAI API key not configured")

        session = await self._get_session()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        if self.organization:
            headers["OpenAI-Organization"] = self.organization

        payload = {
            "model": kwargs.get("model", self.model),
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
        }

        async with session.post(
            self.API_URL,
            headers=headers,
            json=payload
        ) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(f"OpenAI error: {response.status} - {error}")

            data = await response.json()

            latency_ms = int((time.time() - start_time) * 1000)

            choice = data.get("choices", [{}])[0]
            usage = data.get("usage", {})

            return AIResponse(
                content=choice.get("message", {}).get("content", ""),
                provider="openai",
                model=self.model,
                tokens_used=usage.get("total_tokens", 0),
                latency_ms=latency_ms,
                finish_reason=choice.get("finish_reason", "stop"),
                raw_response=data,
            )

    async def is_available(self) -> bool:
        """Check if OpenAI is available."""
        return bool(self.api_key)

    async def close(self):
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
