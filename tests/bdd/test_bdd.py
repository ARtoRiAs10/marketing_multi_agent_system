"""BDD scenarios mirroring tests/bdd/marketing.feature."""
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from marketing_agents.agents import MediaBuyerAgent, Orchestrator
from marketing_agents.memory import AdaptiveMemory


@pytest.fixture()
def state(tmp_path):
    return {"memory": AdaptiveMemory(str(tmp_path / "m.json"))}


@scenario("marketing.feature", "Memory shifts future allocation")
def test_memory_shift(): pass


@scenario("marketing.feature", "Campaign sums to budget")
def test_budget_sum(): pass


@given("a memory where email ROI beat search ROI")
def given_memory(state):
    state["memory"].remember({"product": "x", "audience": "y", "goal": "z"},
                              {"email": 500.0}, {"roi_by_channel": {"email": 9.0, "search": 0.1}})


@given(parsers.parse("a product brief and a {budget:g} budget"))
def given_brief(state, budget):
    state["brief"] = {"product": "Widget", "audience": "professionals", "goal": "intent"}
    state["budget"] = float(budget)


@when("I allocate a budget with equal research scores")
def when_allocate(state):
    research = {"channel_scores": {"search": 2, "email": 2}}
    state["alloc"] = MediaBuyerAgent().run({}, research, state["memory"], 1000.0)


@when("the orchestrator runs a campaign")
def when_campaign(state):
    state["campaign"] = Orchestrator(state["memory"]).run_campaign(state["brief"], state["budget"])


@then("email receives more than its cold-start share")
def then_email(state):
    # cold start would split by scores only (email <= 50%); learned ROI must push it above
    assert state["alloc"]["email"] / 1000.0 > 0.5


@then(parsers.parse("allocations sum to {total:g}"))
def then_sum(state, total):
    assert abs(sum(state["campaign"]["allocation"].values()) - total) < 0.01


@then("copy exists for every funded channel")
def then_copy(state):
    for ch in state["campaign"]["allocation"]:
        assert ch in state["campaign"]["copy_by_channel"]
