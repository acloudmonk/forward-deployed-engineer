# Forward Deployed Engineering learning lab

Work through six modules over 12 weeks while building one customer workflow. The capstone is a support-ticket triage tool that suggests a queue and cites the relevant policy for an analyst to review.

## Learning path

| Weeks | Module | Evidence to produce |
| --- | --- | --- |
| 1–2 | [Customer discovery and scoping](learning/01-discovery/README.md) | Customer brief, workflow map, and timed manual baseline |
| 3–4 | [Backend and data](learning/02-backend-and-data/README.md) | Validated import, database, review API, and rule-based routing |
| 5–6 | [Integration and user feedback](learning/03-integration-and-feedback/README.md) | Review UI, policy integration, audit history, and a change informed by feedback |
| 7–8 | [Applied AI and evaluation](learning/04-ai-and-evaluation/README.md) | Model-assisted routing, a held-out comparison, and failure analysis |
| 9–10 | [Deployment and reliability](learning/05-deployment-and-reliability/README.md) | Staging deployment, service objective, runbook, and rollback drill |
| 11–12 | [Handoff and interview practice](learning/06-handoff-and-interviews/README.md) | Usability trial, case study, demo, and mock interview notes |

## Where work belongs

```text
learning/                    Module guides, study notes, and standalone practice
capstone/support-triage/     The working project and evidence from its delivery
  docs/                      Discovery, design, deployment, and handoff records
```

Keep notes and interview exercises with their modules. Keep code, project data, and measured results with the [capstone](capstone/support-triage/README.md). Add implementation directories when work for that module begins. Each guide links to reading or videos and gives you a concrete check for completion.

## Start here

Open [Module 1](learning/01-discovery/README.md). Fill in the [customer brief](capstone/support-triage/docs/customer-brief.md), write ten synthetic tickets, and record your first timed manual pass in the [baseline log](capstone/support-triage/docs/baseline.md).

## Keep credentials and customer data local

Use synthetic data in tracked fixtures and documentation. Keep credentials in an ignored `.env` file or your environment. Use `capstone/support-triage/data/private/` for local inputs that must stay off GitHub. The `.env.example` naming convention is reserved for templates with placeholders.

To enable the staged secret scan in a new clone, install [Gitleaks](https://github.com/gitleaks/gitleaks#installing) on `PATH` or place `gitleaks.exe` in `.tools/` on Windows, then run `git config --local core.hooksPath .githooks`. The hook rejects force-added ignored files and scans staged changes for credential patterns. Review the staged file list and diff for customer records or other private content before committing.
