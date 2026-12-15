"""CLI: python -m marketing_agents.cli --product "..." --audience "..." --goal "..." --budget 10000"""
import argparse
import json

from .agents import Orchestrator
from .memory import AdaptiveMemory


def main(argv=None):
    ap = argparse.ArgumentParser(prog="marketing-agents")
    ap.add_argument("--product", required=True)
    ap.add_argument("--audience", default="professionals")
    ap.add_argument("--goal", default="awareness")
    ap.add_argument("--budget", type=float, default=10000.0)
    ap.add_argument("--memory", default="campaign_memory.json")
    ap.add_argument("--no-remember", action="store_true")
    args = ap.parse_args(argv)
    brief = {"product": args.product, "audience": args.audience, "goal": args.goal}
    campaign = Orchestrator(AdaptiveMemory(args.memory)).run_campaign(brief, args.budget, remember=not args.no_remember)
    print(json.dumps(campaign, indent=2))


if __name__ == "__main__":
    main()
