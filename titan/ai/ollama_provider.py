"""
TITAN MARKET INTELLIGENCE - Ollama Provider
Local LLM support via Ollama.
"""

import aiohttp
import logging
from typing import List, Optional, Dict, Any

from .base import BaseAIProvider, AIMessage, AIResponse


class OllamaProvider(BaseAIProvider):
    """
    Ollama AI Provider.

    Supports local LLMs via Ollama:
        - llama3, llama3:70b
        - mistral, mixtral
        - codellama
        - phi3
        - gemma
        - And many more...

    Requirements:
        - Ollama installed: https://ollama.ai
        - Model pulled: ollama pull llama3
    """

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def default_model(self) -> str:
        return "llama3"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.base_url = self.config.get("base_url", "http://localhost:11434")
        self.timeout = self.config.get("timeout", 120)
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def chat(
        self,
        messages: List[AIMessage],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """
        Send chat request to Ollama.

        Uses the /api/chat endpoint for chat models.
        """
        import time
        start_time = time.time()

        session = await self._get_session()

        # Convert messages to Ollama format
        ollama_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        payload = {
            "model": kwargs.get("model", self.model),
            "messages": ollama_messages,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }

        try:
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Ollama error: {response.status} - {error_text}")

                data = await response.json()

                latency_ms = int((time.time() - start_time) * 1000)

                return AIResponse(
                    content=data.get("message", {}).get("content", ""),
                    provider="ollama",
                    model=self.model,
                    tokens_used=data.get("eval_count", 0) + data.get("prompt_eval_count", 0),
                    latency_ms=latency_ms,
                    finish_reason="stop" if data.get("done") else "ongoing",
                    raw_response=data,
                )

        except aiohttp.ClientError as e:
            self._get_logger().error(f"Ollama connection error: {e}")
            raise Exception(f"Ollama connection failed: {e}")

    async def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AIResponse:
        """
        Use the /api/generate endpoint for completion models.
        """
        import time
        start_time = time.time()

        session = await self._get_session()

        payload = {
            "model": kwargs.get("model", self.model),
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }

        async with session.post(
            f"{self.base_url}/api/generate",
            json=payload
        ) as response:
            if response.status != 200:
                error_text = await response.text()
                raise Exception(f"Ollama error: {response.status} - {error_text}")

            data = await response.json()

            latency_ms = int((time.time() - start_time) * 1000)

            return AIResponse(
                content=data.get("response", ""),
                provider="ollama",
                model=self.model,
                tokens_used=data.get("eval_count", 0) + data.get("prompt_eval_count", 0),
                latency_ms=latency_ms,
                raw_response=data,
            )

    async def embed(self, text: str) -> List[float]:
        """Get embeddings from Ollama."""
        session = await self._get_session()

        payload = {
            "model": self.config.get("embed_model", "nomic-embed-text"),
            "prompt": text,
        }

        async with session.post(
            f"{self.base_url}/api/embeddings",
            json=payload
        ) as response:
            if response.status != 200:
                raise Exception(f"Ollama embedding error: {response.status}")

            data = await response.json()
            return data.get("embedding", [])

    async def is_available(self) -> bool:
        """Check if Ollama is running."""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as response:
                return response.status == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        """List available models."""
        session = await self._get_session()

        async with session.get(f"{self.base_url}/api/tags") as response:
            if response.status != 200:
                return []

            data = await response.json()
            return [model["name"] for model in data.get("models", [])]

    async def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry."""
        session = await self._get_session()

        payload = {"name": model_name}

        async with session.post(
            f"{self.base_url}/api/pull",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=600)  # 10 min timeout for pull
        ) as response:
            return response.status == 200

    async def close(self):
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
