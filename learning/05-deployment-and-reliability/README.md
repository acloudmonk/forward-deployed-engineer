# Deployment and reliability

**Weeks 9–10**

1. Containerize the app, add a CI job that runs tests, and deploy to staging. Define access for reviewers and keep credentials outside the repository.
2. Instrument request errors and latency. Set a service-level objective for the review queue that reflects the analyst’s experience.
3. Simulate a provider timeout. Verify that analysts can still complete triage and practice reverting to the rule-based baseline.

**Completion check** — Someone else can follow the runbook to deploy, verify service health, and switch the routing mode back to baseline. Record what you observed during the drill.

**Study** — [Docker’s Python guide](https://docs.docker.com/guides/python/) · [Google SRE Workbook on canary releases](https://sre.google/workbook/canarying-releases/) · [The Art of SLOs, Google Cloud Tech video](https://www.youtube.com/watch?v=E3ReKuJ8ewA)
