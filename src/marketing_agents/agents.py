"""The four specialist agents + orchestrator. Each agent is a small class with a
single job and a plain-dict interface — replace any agent's internals (e.g. swap
template copy for an LLM client) without touching the pipeline."""
from typing import ClassVar

from .llm import LLMUnavailable
from .memory import AdaptiveMemory


class ResearcherAgent:
    """Scores channels for the audience/product from a fixed evidence table (offline)."""
    CHANNEL_SIGNALS: ClassVar[dict] = {
        "search": {"intent": 3, "professionals": 1},
        "social": {"awareness": 3, "gen-z": 2, "creators": 2},
        "email": {"retention": 3, "existing-customers": 2},
        "influencer": {"creators": 3, "gen-z": 1},
    }

    def run(self, brief: dict) -> dict:
        text = f"{brief.get('product','')} {brief.get('audience','')} {brief.get('goal','')}".lower()
        scores = {}
        for ch, signals in self.CHANNEL_SIGNALS.items():
            scores[ch] = sum(w for kw, w in signals.items() if kw in text) + 1  # +1 exploration floor
        return {"channel_scores": scores, "audience": brief.get("audience", "")}


class CopywriterAgent:
    """Template copy by default; async LLM variant injected via llm_client.complete(prompt)."""

    TEMPLATES: ClassVar[dict] = {
        "search": "Looking for {product}? Compare features, see real reviews, and buy with confidence.",
        "social": "Meet the {product} everyone's talking about — made for {audience}. Tap to see why.",
        "email": "Hi {first_name}, you asked about better ways to reach your goals. Here is {product}, picked for {audience} like you. Unsubscribe anytime.",
        "influencer": "I tried {product} so you don't have to guess — my honest take for {audience}:",
    }

    def run(self, brief: dict, channels: list[str]) -> dict:
        first = (brief.get("audience") or "friend").split()[0].title() if brief.get("audience") else "friend"
        return {ch: self.TEMPLATES[ch].format(product=brief.get("product", "our product"),
                                              audience=brief.get("audience", "you"), first_name=first)
                for ch in channels if ch in self.TEMPLATES}

    async def run_llm(self, brief: dict, channels: list[str], client) -> dict:
        out = {}
        for ch in channels:
            prompt = (f"Write one short {ch} ad (max 40 words) for '{brief.get('product')}' "
                      f"targeting '{brief.get('audience')}' with goal '{brief.get('goal')}'. "
                      "No unverifiable claims, no price promises.")
            try:
                out[ch] = await client.complete(prompt)
            except (LLMUnavailable, TimeoutError, ValueError, OSError):
                out[ch] = self.run(brief, [ch])[ch]  # offline template fallback
        return out


class MediaBuyerAgent:
    """Allocates budget by combined research score x learned channel ROI weight."""

    def run(self, brief: dict, research: dict, memory: AdaptiveMemory, budget: float) -> dict:
        if budget <= 0: raise ValueError("budget must be positive")
        weights = memory.channel_weights()
        raw = {}
        for ch, score in research["channel_scores"].items():
            raw[ch] = score * (1.0 + max(weights.get(ch, 0.05), 0.0))
        total = sum(raw.values()) or 1.0
        allocation = {ch: round(budget * v / total, 2) for ch, v in raw.items()}
        # fix rounding drift on the largest channel so allocations sum exactly to budget
        drift = round(budget - sum(allocation.values()), 2)
        top = max(allocation, key=allocation.get)
        allocation[top] = round(allocation[top] + drift, 2)
        return allocation


class AnalystAgent:
    """Simulated outcome model for practice (deterministic): ROI by channel quality.

    Real deployments replace simulate_outcomes with measured platform results
    fed back via memory.remember() — that feedback loop is the adaptive part.
    """

    BASE_ROI: ClassVar[dict] = {"search": 2.4, "social": 1.6, "email": 3.1, "influencer": 1.2}

    def simulate_outcomes(self, allocation: dict, brief: dict) -> dict:
        roi = {}
        for ch in allocation:
            base = self.BASE_ROI.get(ch, 1.0)
            # deterministic jitter from the product name (stable per campaign, varies across)
            jitter = ((sum(ord(c) for c in brief.get("product", "")) % 5) - 2) * 0.05
            roi[ch] = round(base * (1 + jitter), 4)
        spend = round(sum(allocation.values()), 2)
        revenue = round(sum(allocation[ch] * roi[ch] for ch in allocation), 2)
        return {"roi_by_channel": roi, "spend": spend, "simulated_revenue": revenue,
                "blended_roi": round(revenue / spend, 4) if spend else 0.0}


class Orchestrator:
    def __init__(self, memory: AdaptiveMemory):
        self.researcher, self.copywriter = ResearcherAgent(), CopywriterAgent()
        self.buyer, self.analyst = MediaBuyerAgent(), AnalystAgent()
        self.memory = memory

    def run_campaign(self, brief: dict, budget: float = 10000.0, remember: bool = True) -> dict:
        research = self.researcher.run(brief)
        allocation = self.buyer.run(brief, research, self.memory, budget)
        active = sorted(allocation, key=lambda c: -allocation[c])
        copy = self.copywriter.run(brief, active)
        outcomes = self.analyst.simulate_outcomes(allocation, brief)
        campaign = {
            "brief": brief, "research": research, "allocation": allocation,
            "copy_by_channel": copy,
            "schedule": {ch: {"share_pct": round(100 * amt / budget, 2)} for ch, amt in allocation.items()},
            "outcomes": outcomes,
            "similar_past_campaigns": [{"similarity": s, "product": e["brief"].get("product"),
                                        "blended_roi": e["outcomes"].get("blended_roi")}
                                       for s, e in self.memory.similar(brief)],
        }
        if remember:
            self.memory.remember(brief, allocation, outcomes)
        return campaign
