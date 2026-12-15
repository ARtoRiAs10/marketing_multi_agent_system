"""Optional free-tier OpenRouter copy client (same pattern as sister repos).
Inject into CopywriterAgent.run_llm; failures fall back to templates there."""
import os

import httpx


class LLMUnavailable(RuntimeError):
    pass


class OpenRouterCopyClient:
    def __init__(self, api_key=None, model=None, transport=None):
        self._key = api_key if api_key is not None else os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or os.getenv("AI_MODEL", "openrouter/free")
        self._transport = transport

    async def complete(self, prompt: str) -> str:
        if not self._key:
            raise LLMUnavailable("OPENROUTER_API_KEY not set")
        async with httpx.AsyncClient(timeout=60.0, transport=self._transport) as c:
            r = await c.post("https://openrouter.ai/api/v1/chat/completions",
                             headers={"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"},
                             json={"model": self.model, "temperature": 0.7,
                                   "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
