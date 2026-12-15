"""Benchmarks — full campaign latency + adaptive-memory effect size.
Run: PYTHONPATH=src python benchmarks/bench.py"""
import sys
import tempfile
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from marketing_agents.agents import Orchestrator
from marketing_agents.memory import AdaptiveMemory

tmp = tempfile.mkdtemp()
mem = AdaptiveMemory(f"{tmp}/m.json")
orch = Orchestrator(mem)
brief = {"product": "CRM Tool", "audience": "professionals", "goal": "intent"}
n = 200
dt = timeit.timeit(lambda: orch.run_campaign(brief, 10000.0, remember=False), number=n)
print(f"run_campaign (no remember): {dt:.3f}s/{n} ({dt/n*1000:.2f} ms/run)")

# Adaptive effect: cold-start allocation vs after 5 remembered email-win episodes.
cold = Orchestrator(AdaptiveMemory(f"{tmp}/cold.json")).run_campaign(brief, 10000.0, remember=False)
warm_mem = AdaptiveMemory(f"{tmp}/warm.json")
for _ in range(5):
    warm_mem.remember({"product": "CRM Tool", "audience": "professionals", "goal": "retention"},
                      {"email": 100.0}, {"roi_by_channel": {"email": 9.0, "search": 0.2, "social": 0.3}})
warm = Orchestrator(warm_mem).run_campaign({**brief, "goal": "retention"}, 10000.0, remember=False)
print(f"cold email share={cold['allocation'].get('email',0)/100:.2f}% roi={cold['outcomes']['blended_roi']}")
print(f"warm email share={warm['allocation'].get('email',0)/100:.2f}% roi={warm['outcomes']['blended_roi']}")
print(f"adaptive shift: email share {cold['allocation'].get('email',0)/100:.2f}% -> {warm['allocation'].get('email',0)/100:.2f}%")
