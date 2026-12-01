# Support-ticket triage capstone

A proposed pilot for a small operations team. Analysts review suggested queues and policy citations, then approve or correct the final routing decision. Start with manual triage as the workflow baseline. Add a rule-based router before comparing model-assisted routing.

## Project layout

| Path | Purpose | Starts in |
| --- | --- | --- |
| `docs/` | Customer brief, baseline, design decisions, runbook, and case study | Module 1 |
| `data/` | Synthetic tickets and policies used by the demo and tests | Module 1 |
| `app/` | API, ingestion, persistence, routing, and review UI | Module 2 |
| `tests/` | API, database, and workflow tests | Module 2 |
| `evals/` | Labeled evaluation cases, runner, and comparison results | Module 4 |

Add the implementation folders as you begin the listed modules. Keep the eval set separate from demo fixtures. Document results with the sample size and whether the data and sessions were simulated.

## First project records

- [Customer brief](docs/customer-brief.md)
- [Manual baseline log](docs/baseline.md)
- [Synthetic routing policy](data/routing-policy.md)
- [Synthetic ticket fixtures](data/tickets.csv) and [answer key](data/expected-routes.csv)
