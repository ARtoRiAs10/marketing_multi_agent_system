
import pytest

from marketing_agents.agents import CopywriterAgent, MediaBuyerAgent, Orchestrator, ResearcherAgent
from marketing_agents.memory import AdaptiveMemory, jaccard


def test_jaccard():
    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)
    assert jaccard(set(), {"a"}) == 0.0

def test_researcher_scores_intent_audience_to_search():
    r = ResearcherAgent().run({"product": "CRM", "audience": "professionals with intent", "goal": "intent"})
    assert r["channel_scores"]["search"] > r["channel_scores"]["email"]

def test_copywriter_templates_fill_fields():
    copy = CopywriterAgent().run({"product": "Shoe", "audience": "runners"}, ["search", "email"])
    assert "Shoe" in copy["search"] and "running" in copy["email"].lower() or "runners" in copy["email"]

def test_allocation_sums_to_budget_and_weights_shift_with_memory(tmp_path):
    mem = AdaptiveMemory(str(tmp_path / "m.json"))
    research = {"channel_scores": {"search": 4, "email": 1}}
    alloc = MediaBuyerAgent().run({}, research, mem, 1000.0)
    assert sum(alloc.values()) == pytest.approx(1000.0, abs=0.01)
    # teach memory email >> search, re-allocate: email share must grow
    mem.remember({"product": "x"}, alloc, {"roi_by_channel": {"email": 9.0, "search": 0.1}})
    alloc2 = MediaBuyerAgent().run({}, research, mem, 1000.0)
    assert alloc2["email"] > alloc["email"]

def test_memory_persists_and_retrieves_similar(tmp_path):
    path = str(tmp_path / "m.json")
    mem = AdaptiveMemory(path)
    brief = {"product": "Running Shoes", "audience": "runners", "goal": "awareness"}
    Orchestrator(mem).run_campaign(brief, budget=5000.0)
    from pathlib import Path as _P
    assert _P(path).exists()
    mem2 = AdaptiveMemory(path)
    assert len(mem2.episodes) == 1
    sims = mem2.similar({"product": "Running Shoes Pro", "audience": "runners", "goal": "awareness"})
    assert sims and sims[0][0] > 0.5

def test_orchestrator_full_campaign_shape(tmp_path):
    camp = Orchestrator(AdaptiveMemory(str(tmp_path / "m.json"))).run_campaign(
        {"product": "CRM Tool", "audience": "professionals", "goal": "intent"}, budget=20000.0)
    for key in ("allocation", "copy_by_channel", "schedule", "outcomes"):
        assert key in camp
    assert camp["outcomes"]["spend"] == 20000.0 or abs(camp["outcomes"]["spend"] - 20000.0) < 0.02  # rounding absorbed in spend? allocation sums exact
    assert sum(camp["allocation"].values()) == pytest.approx(20000.0, abs=0.01)
