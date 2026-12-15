"""HTTP API: POST /campaign {product,audience,goal,budget} -> full campaign plan."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .agents import Orchestrator
from .memory import AdaptiveMemory

app = FastAPI(title="Marketing Multi-Agent System", version="1.0.0")
_memory: AdaptiveMemory | None = None


def _mem():
    global _memory
    if _memory is None:
        _memory = AdaptiveMemory("campaign_memory.json")
    return _memory


class Brief(BaseModel):
    product: str = Field(min_length=1, max_length=200)
    audience: str = Field(default="professionals", max_length=200)
    goal: str = Field(default="awareness", max_length=100)
    budget: float = Field(default=10000.0, gt=0, le=100_000_000)


@app.get("/health")
def health():
    return {"status": "healthy", "episodes": len(_mem().episodes)}


@app.post("/campaign")
def campaign(brief: Brief):
    return Orchestrator(_mem()).run_campaign(
        {"product": brief.product, "audience": brief.audience, "goal": brief.goal}, brief.budget)
