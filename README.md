# marketing_multi_agent_system — multi-agent marketing with adaptive memory

Four specialist agents (Researcher → Copywriter → MediaBuyer → Analyst) coordinated by an orchestrator, with an **adaptive memory** that learns channel ROI from past campaigns and shifts future budget accordingly. Offline-first: template copy by default, optional free-tier LLM copy (`openrouter/free`) with automatic fallback.

## Quick start
```bash
pip install -e .
PYTHONPATH=src python -m marketing_agents.cli --product "CRM Tool" --audience professionals --goal intent --budget 10000
uvicorn marketing_agents.api:app --port 8000     # POST /campaign · GET /health
```

## Tests & benchmarks
```bash
ruff check . && PYTHONPATH=src python -m pytest -q --cov=src/marketing_agents   # 10 tests
PYTHONPATH=src python benchmarks/bench.py
```

## Benchmark results (measured — [BENCHMARKS.md](BENCHMARKS.md))
| Metric | Before | After |
|---|---|---|
| Code | claim-only README | full agent pipeline |
| Campaign latency | — | **0.04 ms/run** |
| Adaptive shift (email share after 5 remembered email wins) | — | **11.83% → 89.39%** (simulated ROI 2.2484 → 2.9743) |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| Paragraph claiming a comprehensive system | Working agents + memory + CLI/API | Researcher scoring, MediaBuyer allocation (score × learned ROI), Copywriter templates/LLM, Analyst simulation, JSON episodic memory with Jaccard retrieval |
| Fixed allocation would ignore history | Budget follows proven channels | `channel_weights()` from remembered ROI with cold-start priors (bench-measured shift) |
| LLM-everything fragility | Offline resilience | Templates default; LLM injected optionally, any failure falls back to templates (mock-tested) |
| 0 tests | 10 tests (unit/API/LLM/BDD) | Allocation-sum invariant, memory-shift BDD, overspend validation 422 |

## Architecture
```mermaid
flowchart LR
  BRIEF["brief<br/>product · audience · goal · budget"] --> R["Researcher<br/>channel scores"]
  R --> B["MediaBuyer<br/>score × learned ROI"]
  B --> C["Copywriter<br/>templates / free LLM"]
  B --> A["Analyst<br/>simulated outcomes"]
  A --> MEM["AdaptiveMemory (JSON)<br/>episodes · Jaccard retrieval · ROI weights"]
  MEM -.-> B
```

## Deployment
Docker web service included (non-root, `/health`, memory volume at `/data`): `docker build -t marketing-agents . && docker run -p 8000:8000` → Render/Fly/Railway ready. Honest scope: outcomes are a deterministic simulation for practice — wire real platform results into `AnalystAgent` + `memory.remember()` for live adaptation, and review copy before real spend.

## Docs & license
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP + prompt-injection notes) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
