# Support-ticket triage capstone

A proposed pilot for a small operations team. Analysts review suggested queues and policy citations, then approve or correct the final routing decision. Start with manual triage as the workflow baseline. Add a rule-based router before comparing model-assisted routing.

## Project layout

| Path | Purpose | Starts in |
| --- | --- | --- |
| `docs/` | Customer brief, baseline, design decisions, runbook, and case study | Module 1 |
| `data/` | Synthetic tickets and policies used by the demo and tests | Module 1 |
| `app/` | API, ingestion, persistence, routing, and review UI | Modules 2–3 |
| `tests/` | API, database, and workflow tests | Module 2 |
| `queries/` | SQL exercises and operational reports | Module 2 |
| `evals/` | Labeled evaluation cases, runner, and comparison results | Module 4 |

Add the implementation folders as you begin the listed modules. Keep the eval set separate from demo fixtures. Document results with the sample size and whether the data and sessions were simulated.

## Run the Module 2 backend

Use Python 3.12 and Docker Compose. From this directory in PowerShell, run the setup and start the API.

```powershell
docker compose up -d --wait db
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:DATABASE_URL = 'postgresql://triage:triage_local@127.0.0.1:55432/triage'
.\.venv\Scripts\python.exe -m app.db
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

Use the bundled PostgreSQL credentials for local synthetic data. The database and API bind to loopback. In a second PowerShell terminal in this directory, import the fixture twice and review one ticket.

```powershell
$api = 'http://127.0.0.1:8000'
curl.exe --fail -F 'file=@data/tickets.csv;type=text/csv' "$api/tickets/import"
curl.exe --fail -F 'file=@data/tickets.csv;type=text/csv' "$api/tickets/import"
Invoke-RestMethod "$api/tickets?limit=3"
$review = @{ queue = 'incident'; escalate = $true; reason = 'Verified broad impact and no workaround.' }
Invoke-RestMethod -Method Put -Uri "$api/tickets/T002/review" -ContentType 'application/json' -Body ($review | ConvertTo-Json)
Invoke-RestMethod "$api/tickets/T002"
```

On a fresh database, the first import inserts 24 rows and the second reports 24 duplicates. The pending queue shows escalations first. A malformed row returns `422` with its line number. If a valid row repeats a ticket ID with different content, the import returns `409` and rolls back the batch. The review endpoint records a final decision, accepts identical retries, and returns `409` on a conflicting retry. The original suggestion stays available alongside the decision.

The router uses text patterns for the [synthetic policy](data/routing-policy.md) and defaults to `needs-info` when no pattern matches. The answer key is used in tests. The patterns cover the supplied fixtures and still need evaluation on independently written cases.

## Review tickets in the browser

Run the schema setup command above when upgrading an existing local database. Import the synthetic fixture, then open [the review queue](http://127.0.0.1:8000/). Open a pending ticket to read its suggested route, cited policy rule, and the rule's trigger from the read-only policy file.

Enter a reviewer name and a reason, then keep or adjust the queue and escalation flag before recording the final decision. The ticket shows the original suggestion alongside the saved routing decision, reviewer, and timestamp. Reopen a saved ticket from **Recent decisions** or by its existing review URL. Older API decisions with no recorded name show **Unknown reviewer**. The reviewer name is self-reported in this local prototype.

See the [simulated walkthrough](docs/review-walkthrough.md) for the workflow check and the change it prompted.

## Test and inspect the database

```powershell
$env:TEST_DATABASE_URL = 'postgresql://triage:triage_local@127.0.0.1:55432/triage'
.\.venv\Scripts\python.exe -m pytest -q
Get-Content -Raw queries/review-metrics.sql | docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U triage -d triage
```

The API tests create and remove isolated PostgreSQL schemas. Set `TEST_DATABASE_URL` to include them. The SQL report measures elapsed time from import to final review by queue. That includes time waiting in the queue, while the Module 1 baseline measures active analyst time.

Stop the API with Ctrl+C and run `docker compose stop db` to stop the local database while preserving data.

## First project records

- [Customer brief](docs/customer-brief.md)
- [Manual baseline log](docs/baseline.md)
- [Synthetic routing policy](data/routing-policy.md)
- [Synthetic ticket fixtures](data/tickets.csv) and [answer key](data/expected-routes.csv)
