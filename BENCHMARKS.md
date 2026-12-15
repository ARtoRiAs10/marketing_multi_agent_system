# Benchmarks — marketing_multi_agent_system

Reproduce: `PYTHONPATH=src python benchmarks/bench.py` (offline templates; LLM path is mock-tested, not timed against a live model).

| Metric | Result |
|---|---|
| Full campaign (research→allocate→copy→schedule→simulate) | **0.04 ms/run** (200 runs, no-remember) |
| Adaptive effect: email budget share, cold-start memory | 11.83% (blended simulated ROI 2.2484) |
| Adaptive effect: after 5 remembered email-win episodes | **89.39%** (ROI 2.9743) |
| Allocation integrity | sums to budget exactly (rounding drift absorbed, asserted in tests) |

Before: README claimed a "comprehensive, production-ready" system — the repo contained
one paragraph and no code. After: the pipeline exists, is measured, and the adaptive
memory demonstrably shifts allocation (+77.56 pp email share in the bench scenario;
simulated outcomes are a practice model — real ROI must come from platform feedback
via `memory.remember(...)`, documented in agents.AnalystAgent).
