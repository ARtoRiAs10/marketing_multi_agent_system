# Contributing

```bash
pip install -e . -r requirements-dev.txt
ruff check . && PYTHONPATH=src python -m pytest -q --cov=src/marketing_agents
PYTHONPATH=src python -m marketing_agents.cli --product "CRM Tool" --audience professionals --goal intent
```

Rules: agents stay single-job with dict interfaces; budget math must always sum exactly; simulated outcomes must stay labelled simulated. GPL-3.0-or-later.
