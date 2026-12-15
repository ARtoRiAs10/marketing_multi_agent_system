import asyncio

import httpx
from fastapi.testclient import TestClient

from marketing_agents.agents import CopywriterAgent
from marketing_agents.api import app
from marketing_agents.llm import OpenRouterCopyClient

client = TestClient(app)


def test_health_and_campaign(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # memory file lands in tmp
    assert client.get("/health").json()["status"] == "healthy"
    r = client.post("/campaign", json={"product": "CRM", "audience": "professionals", "goal": "intent", "budget": 5000})
    assert r.status_code == 200
    body = r.json()
    assert abs(sum(body["allocation"].values()) - 5000) < 0.01
    assert client.post("/campaign", json={"product": "", "budget": -5}).status_code == 422


def test_llm_copy_with_mock_and_template_fallback():
    def handler(req):
        return httpx.Response(200, json={"choices": [{"message": {"content": "LLM copy!"}}]})
    agent = CopywriterAgent()
    good = OpenRouterCopyClient(api_key="t", transport=httpx.MockTransport(handler))
    out = asyncio.run(agent.run_llm({"product": "X", "audience": "y", "goal": "g"}, ["search"], good))
    assert out["search"] == "LLM copy!"
    bad = OpenRouterCopyClient(api_key="")  # raises LLMUnavailable -> template fallback
    out2 = asyncio.run(agent.run_llm({"product": "X", "audience": "y", "goal": "g"}, ["search"], bad))
    assert "X" in out2["search"]
