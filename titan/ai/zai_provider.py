"""
TITAN MARKET INTELLIGENCE - Z AI Provider
Support for Z AI / Zephyr / Open-source models via API.
"""

import aiohttp
from typing import List, Optional, Dict, Any

from .base import BaseAIProvider, AIMessage, AIResponse


class ZAIProvider(BaseAIProvider):
    """
    Z AI Provider.

    Supports various AI model APIs:
        - Hugging Face Inference API
        - Together AI
        - Fireworks AI
        - Replicate
        - Any OpenAI-compatible API

    Configure via base_url and api_key.
    """

    @property
    def provider_name(self) -> str:
        return "zai"

    @property
    def default_model(self) -> str:
        return "zephyr-7b-beta"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)

        # Support multiple backends
        self.backend = self.config.get("backend", "huggingface")  # huggingface | together | fireworks | replicate | custom

        # API configuration
        self.api_key = self.config.get("api_key", "")
        self.base_url = self._get_backend_url()

        self._session: Optional[aiohttp.ClientSession] = None

    def _get_backend_url(self) -> str:
        """Get API URL based on backend."""
        backends = {
            "huggingface": "https://api-inference.huggingface.co/models",
            "together": "https://api.together.xyz/v1/chat/completions",
            "fireworks": "https://api.fireworks.ai/inference/v1/chat/completions",
            "replicate": "https://api.replicate.com/v1/predictions",
            "custom": self.config.get("base_url", ""),
        }
        return self.config.get("base_url", backends.get(self.backend, ""))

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
        """Send chat request."""
        import time
        start_time = time.time()

        if self.backend in ["together", "fireworks"]:
            return await self._openai_compatible_chat(messages, temperature, max_tokens, **kwargs)
        elif self.backend == "huggingface":
            return await self._huggingface_chat(messages, temperature, max_tokens, **kwargs)
        else:
            return await self._custom_chat(messages, temperature, max_tokens, **kwargs)

    async def _openai_compatible_chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """Chat using OpenAI-compatible API."""
        import time
        start_time = time.time()

        session = await self._get_session()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": kwargs.get("model", self.model),
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
        }

        async with session.post(
            self.base_url,
            headers=headers,
            json=payload
        ) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(f"Z AI error: {response.status} - {error}")

            data = await response.json()

            latency_ms = int((time.time() - start_time) * 1000)

            choice = data.get("choices", [{}])[0]
            usage = data.get("usage", {})

            return AIResponse(
                content=choice.get("message", {}).get("content", ""),
                provider="zai",
                model=self.model,
                tokens_used=usage.get("total_tokens", 0),
                latency_ms=latency_ms,
                raw_response=data,
            )

    async def _huggingface_chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """Chat using Hugging Face Inference API."""
        import time
        start_time = time.time()

        session = await self._get_session()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # Format prompt for text generation models
        prompt = self._format_prompt(messages)

        url = f"{self.base_url}/{kwargs.get('model', self.model)}"

        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": max_tokens or self.max_tokens,
                "temperature": temperature or self.temperature,
                "return_full_text": False,
            }
        }

        async with session.post(
            url,
            headers=headers,
            json=payload
        ) as response:
            if response.status != 200:
                error = await response.text()
                raise Exception(f"HuggingFace error: {response.status} - {error}")

            data = await response.json()

            latency_ms = int((time.time() - start_time) * 1000)

            # HF returns list of results
            if isinstance(data, list) and len(data) > 0:
                content = data[0].get("generated_text", "")
            else:
                content = data.get("generated_text", "")

            return AIResponse(
                content=content,
                provider="zai",
                model=self.model,
                latency_ms=latency_ms,
                raw_response=data,
            )

    async def _custom_chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """Chat using custom API endpoint."""
        # Assume OpenAI-compatible if custom
        return await self._openai_compatible_chat(messages, temperature, max_tokens, **kwargs)

    def _format_prompt(self, messages: List[AIMessage]) -> str:
        """Format messages into a single prompt for text generation models."""
        parts = []
        for msg in messages:
            if msg.role == "system":
                parts.append(f"<|system|>\n{msg.content}</s>")
            elif msg.role == "user":
                parts.append(f"<|user|>\n{msg.content}</s>")
            elif msg.role == "assistant":
                parts.append(f"<|assistant|)\n{msg.content}</s>")

        parts.append("<|assistant|)\n")
        return "\n".join(parts)

    async def is_available(self) -> bool:
        return bool(self.api_key)

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
