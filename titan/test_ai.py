"""
TITAN MARKET INTELLIGENCE - AI Integration Test
Test script for Ollama and other AI providers.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai.ollama_provider import OllamaProvider
from ai.openai_provider import OpenAIProvider
from ai.anthropic_provider import AnthropicProvider
from ai.zai_provider import ZAIProvider
from ai.narrative_generator import NarrativeGenerator, AIManager
from ai.base import AIMessage


async def test_ollama():
    """Test Ollama provider."""
    print("\n" + "=" * 60)
    print("Testing Ollama Provider")
    print("=" * 60)

    # Use your available model
    provider = OllamaProvider({
        "model": "lfm2.5-thinking:latest",  # Use your available model
        "base_url": "http://localhost:11434"
    })

    # Check availability
    print("\n1. Checking Ollama availability...")
    available = await provider.is_available()
    print(f"   Available: {available}")

    if not available:
        print("   Ollama is not running. Start it with: ollama serve")
        return False

    # List models
    print("\n2. Listing available models...")
    models = await provider.list_models()
    print(f"   Models: {models}")

    # Test chat
    print("\n3. Testing chat completion...")
    messages = [
        AIMessage(role="system", content="You are a helpful market analyst."),
        AIMessage(role="user", content="Explain why EUR/USD might be trending lower in 2 sentences."),
    ]

    try:
        response = await provider.chat(messages, max_tokens=200)
        print(f"   Response: {response.content}")
        print(f"   Latency: {response.latency_ms}ms")
        print(f"   Tokens: {response.tokens_used}")
        await provider.close()
        return True
    except Exception as e:
        print(f"   Error: {e}")
        await provider.close()
        return False


async def test_narrative_generator():
    """Test narrative generation."""
    print("\n" + "=" * 60)
    print("Testing Narrative Generator")
    print("=" * 60)

    generator = NarrativeGenerator({
        "provider": "ollama",
        "model": "lfm2.5-thinking:latest"  # Use your available model
    })

    # Test with mock data
    recommendation = {
        "symbol": "EURUSD",
        "recommendaton": "BULLISH",
        "conviction_stars": 4,
        "confidence_pct": 75,
        "analyst_agreement": "5/7 bullish, 2/7 neutral",
    }

    analyst_reports = [
        {"analyst_name": "Market Structure", "verdict": "BULLISH", "confidence": 0.8, "key_findings": ["Bullish OB at 1.0850"]},
        {"analyst_name": "Quantitative", "verdict": "BULLISH", "confidence": 0.7, "key_findings": ["Trending regime detected"]},
    ]

    market_context = {
        "current_price": 1.0900,
        "regime": "TRENDING_UP",
        "session": "LONDON",
    }

    print("\nGenerating narrative...")
    try:
        narrative = await generator.generate_recommendation_narrative(
            recommendation, analyst_reports, market_context
        )
        print(f"\nGenerated Narrative:\n{narrative}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        # Fall back to basic narrative
        basic = generator._generate_basic_narrative(recommendation)
        print(f"\nBasic Narrative (fallback):\n{basic}")
        return False


async def main():
    """Run all tests."""
    print("=" * 60)
    print("TITAN AI Integration Test Suite")
    print("=" * 60)

    results = {}

    # Test Ollama
    results["ollama"] = await test_ollama()

    # Test narrative generator
    results["narrative"] = await test_narrative_generator()

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    for provider, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"{provider}: {status}")

    print("\n" + "=" * 60)
    print("Available Models")
    print("=" * 60)
    print("""
Your Ollama models:
  - hf.co/unsloth/GLM-4.7-Flash-GGUF:Q4_K_M
  - lfm2.5-thinking:latest

To use these models, update config/settings.yaml:
  llm:
    provider: "ollama"
    model: "lfm2.5-thinking:latest"

Or pull a new model:
  ollama pull llama3
  ollama pull mistral
  ollama pull phi3
    """)


if __name__ == "__main__":
    asyncio.run(main())
