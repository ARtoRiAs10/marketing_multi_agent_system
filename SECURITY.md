# Security & OWASP checklist

Report via GitHub Security Advisories. Simulated outcomes are practice data — never present them as real campaign results.

| OWASP 2021 | Control |
|---|---|
| A03 Prompt injection | Brief fields are length-capped (pydantic) and interpolated into copy prompts as data; copy prompts instruct no unverifiable claims. LLM output is campaign copy only — it never executes, allocates budget, or modifies memory directly (allocation is deterministic code). |
| A05 Misconfiguration | API key via env only (`.env.example`), lazy read; campaign memory file path is server-side config, not user input (CLI `--memory` is operator-controlled). |
| A04 Insecure design | Budget bounds (0 < budget ≤ 1e8), allocation always sums to budget (tested), no external spend channels exist — the system plans, humans spend. |
| A06 Components | Current-major deps + Dependabot weekly. |
| Data handling | Memory file contains briefs/outcomes you feed it — treat `campaign_memory.json` as sensitive business data (gitignored). |
