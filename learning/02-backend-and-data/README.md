# Backend and data

**Weeks 3–4**

1. Model tickets, queues, and review decisions in PostgreSQL. Practice joins, constraints, transactions, and query plans with the project data.
2. Build a CSV importer, a review API, and rule-based routing. Return actionable errors for invalid rows and define what happens when a batch partly fails.
3. Test the normal path and duplicate import. Practice writing a SQL query for queue volume and median time to decision.

**Completion check** — A synthetic ticket moves from CSV through routing to a saved decision. Importing the same CSV twice produces one record per ticket.

**Study** — [FastAPI testing guide](https://fastapi.tiangolo.com/tutorial/testing/) · [AWS Builders’ Library on idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [Harvard CS50 SQL video on joins and relationships](https://cs50.harvard.edu/sql/weeks/1/) · [Harvard CS50 SQL video on optimization](https://cs50.harvard.edu/sql/weeks/5/)
