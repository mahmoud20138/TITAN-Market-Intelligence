"""
TITAN MARKET INTELLIGENCE - Anthropic Provider
Claude models support.
"""

import aiohttp
from typing import List, Optional, Dict, Any

from .base import BaseAIProvider, AIMessage, AIResponse


class AnthropicProvider(BaseAIProvider):
    """
    Anthropic AI Provider.

    Supports:
        - Claude 3 Opus
        - Claude 3 Sonnet
        - Claude 3 Haiku
        - Claude 3.5 Sonnet
    """

    API_URL = "https://api.anthropic.com/v1/messages"

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def default_model(self) -> str:
        return "claude-3-sonnet-20240229"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.api_key = self.config.get("api_key", "")
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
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
        """Send chat request to Anthropic."""
        import time
        start_time = time.time()

        if not self.api_key:
            raise ValueError("Anthropic API key not configured")

        session = await self._get_session()

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        # Anthropic expects system message separately
        system_msg = ""
        chat_messages = []

        for msg in messages:
            if msg.role == "system":
                system_msg = msg.content
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        payload = {
            "model": kwargs.get("model", self.model),
            "max_tokens": max_tokens or self.max_tokens,
            "messages": chat_messages,
        }

        if system_msg:
            payload["system"] = system_msg

        if temperature is not None:
            payload["temperature"] = temperature

        async with session.post(
            self.API_URL,
            headers=headers,
            json=payload
        ) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(f"Anthropic error: {response.status} - {error}")

            data = await response.json()

            latency_ms = int((time.time() - start_time) * 1000)

            content = ""
            for block in data.get("content", []):
                if block.get("type") == "text":
                    content += block.get("text", "")

            usage = data.get("usage", {})

            return AIResponse(
                content=content,
                provider="anthropic",
                model=self.model,
                tokens_used=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
                latency_ms=latency_ms,
                raw_response=data,
            )

    async def is_available(self) -> bool:
        return bool(self.api_key)

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
