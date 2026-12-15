"""Marketing multi-agent system with adaptive memory.

Agents: Researcher -> Copywriter -> MediaBuyer -> Analyst, coordinated by an
Orchestrator. Memory is a JSON episodic store: past campaign outcomes bias
future channel/budget choices (adaptive). LLM copy is optional (injectable
client, free OpenRouter model pattern); offline templates are the default.
"""
__version__="1.0.0"
