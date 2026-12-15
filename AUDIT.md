# AUDIT — marketing_multi_agent_system (SKILL.md Phase 0; Module D-adjacent: multi-agent LLM system)

Detected: **empty repo** — a README claiming a comprehensive adaptive-memory multi-agent system with zero code behind it. Built from the name + that claim, honestly:

- **Agents** (`agents.py`): Researcher (channel scoring from brief signals), Copywriter (per-channel templates; optional injected LLM client with template fallback), MediaBuyer (budget = research score × learned ROI weight, exact-sum rounding), Analyst (deterministic simulated outcomes for practice — clearly labelled, replaceable with real platform feedback), Orchestrator (pipeline + similar-past-campaign retrieval).
- **Adaptive memory** (`memory.py`): JSON episodic store; Jaccard brief similarity; channel weights = mean historical ROI with cold-start priors. Bench proves the loop moves money: email share 11.83% → 89.39% after 5 email-win episodes.
- **Interfaces**: CLI (offline-first) + FastAPI (`POST /campaign`, `/health`), free-tier OpenRouter copy client (`openrouter/free`, lazy key) following the sister-repo pattern.

Gates: ruff ✓ | pytest 10 ✓ | bench ✓ (0.04ms/campaign)
Needs human: plug real ad-platform results into `AnalystAgent`/memory for live adaptation; review generated copy before any real spend; add auth/rate-limiting before public API exposure.
