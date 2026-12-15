"""Adaptive episodic memory: campaign outcomes persisted as JSON, retrieved by similarity.

Similarity = token overlap (Jaccard) between briefs. Channel weights are learned
as average ROI per channel from memory — the "adaptive" part — with a cold-start
prior so a new system still allocates sensibly.
"""
import json
import re
from pathlib import Path


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def jaccard(a: set, b: set) -> float:
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)


class AdaptiveMemory:
    def __init__(self, path: str = "campaign_memory.json"):
        self.path = Path(path)
        self.episodes = self._load()

    def _load(self):
        if self.path.exists():
            return json.loads(self.path.read_text())
        return []

    def save(self):
        self.path.write_text(json.dumps(self.episodes, indent=2))

    def remember(self, brief: dict, allocation: dict, outcomes: dict):
        self.episodes.append({"brief": brief, "allocation": allocation, "outcomes": outcomes})
        self.save()

    def similar(self, brief: dict, k: int = 3):
        bt = _tokens(" ".join(f"{brief.get('product','')} {brief.get('audience','')} {brief.get('goal','')}"))
        scored = sorted(((jaccard(bt, _tokens(" ".join(f"{e['brief'].get('product','')} {e['brief'].get('audience','')} {e['brief'].get('goal','')}"))), e)
                         for e in self.episodes), key=lambda x: -x[0])
        return [(round(s, 4), e) for s, e in scored[:k] if s > 0]

    def channel_weights(self):
        """Average ROI per channel from memory; cold-start prior: search/social/email."""
        totals, counts = {}, {}
        for e in self.episodes:
            for ch, roi in e.get("outcomes", {}).get("roi_by_channel", {}).items():
                totals[ch] = totals.get(ch, 0.0) + roi; counts[ch] = counts.get(ch, 0) + 1
        weights = {ch: round(totals[ch] / counts[ch], 4) for ch in totals}
        for ch, prior in (("search", 0.20), ("social", 0.15), ("email", 0.10)):
            weights.setdefault(ch, prior)
        return weights
