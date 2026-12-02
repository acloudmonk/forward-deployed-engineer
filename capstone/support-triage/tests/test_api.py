import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from app import db
from app.main import app

PROJECT_DIR = Path(__file__).resolve().parents[1]
HEADER = b"ticket_id,subject,description\n"


@pytest.fixture
def test_url():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to run PostgreSQL integration tests.")

    schema = f"triage_test_{uuid4().hex}"
    with psycopg.connect(url, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            scoped_url = make_conninfo(url, options=f"-c search_path={schema}")
            db.init_schema(scoped_url)
            yield scoped_url
        finally:
            connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


@pytest.fixture
def client(test_url, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, db.database_url, lambda: test_url)
    with TestClient(app) as test_client:
        yield test_client


def upload(client, payload):
    return client.post("/tickets/import", files={"file": ("tickets.csv", payload, "text/csv")})


def test_import_replay_and_saved_review(client, test_url):
    payload = (PROJECT_DIR / "data" / "tickets.csv").read_bytes()
    assert upload(client, payload).json() == {"inserted": 24, "duplicates": 0}
    assert upload(client, payload).json() == {"inserted": 0, "duplicates": 24}

    first_page = client.get("/tickets", params={"limit": 2}).json()
    assert [item["ticket_id"] for item in first_page] == ["T002", "T006"]
    assert client.get("/tickets", params={"limit": 1, "offset": 2}).json()[0]["ticket_id"] == "T007"
    assert first_page[0]["policy_rule"] == "P1"

    body = {"queue": "needs-info", "escalate": False, "reason": "Ask which approval path failed."}
    decision = client.put("/tickets/T002/review", json=body)
    assert decision.status_code == 200
    assert client.put("/tickets/T002/review", json=body).json() == decision.json()
    assert client.put("/tickets/T002/review", json={**body, "queue": "access"}).status_code == 409

    saved = client.get("/tickets/T002").json()
    assert saved["suggested_queue"] == "incident"
    assert saved["review_queue"] == "needs-info"
    assert saved["review_reason"] == body["reason"]
    assert saved["decided_at"] == decision.json()["decided_at"]
    assert len(client.get("/tickets").json()) == 23

    metrics = (PROJECT_DIR / "queries" / "review-metrics.sql").read_text(encoding="utf-8")
    with psycopg.connect(test_url) as connection:
        rows = {queue: (count, median) for queue, count, median in connection.execute(metrics)}
    assert len(rows) == 5
    assert rows["needs-info"][0] == 1 and rows["needs-info"][1] >= 0
    assert rows["incident"] == (0, None)


def test_invalid_row_and_conflict_leave_batch_unwritten(client):
    invalid = upload(client, HEADER + b"A1,Invoice,Duplicate charge\nA2,\n")
    assert invalid.status_code == 422
    assert "Line 3" in invalid.json()["detail"]
    assert client.get("/tickets").json() == []

    assert upload(client, HEADER + b"Z1,Invoice,Duplicate charge\n").status_code == 200
    conflict = upload(client, HEADER + b"A1,Invoice,Duplicate charge\nZ1,Invoice,New content\n")
    assert conflict.status_code == 409
    assert "Z1" in conflict.json()["detail"]
    assert client.get("/tickets/A1").status_code == 404
    assert client.get("/tickets/Z1").json()["description"] == "Duplicate charge"


def test_concurrent_imports_create_one_ticket(client):
    payload = HEADER + b"A1,Invoice,Duplicate charge\n"
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: upload(client, payload), range(2)))
    assert [response.status_code for response in responses] == [200, 200]
    assert sorted(response.json()["inserted"] for response in responses) == [0, 1]
    assert [item["ticket_id"] for item in client.get("/tickets").json()] == ["A1"]


def test_review_validates_input_and_ticket_existence(client):
    review = {"queue": "access", "escalate": False, "reason": "Routine reset"}
    assert client.put("/tickets/A1/review", json=review).status_code == 404
    assert client.put("/tickets/A1/review", json={**review, "queue": "unknown"}).status_code == 422
    assert client.put("/tickets/A1/review", json={**review, "reason": "  "}).status_code == 422



def test_browser_review_shows_policy_records_reviewer_and_keeps_decision_findable(client):
    payload = (PROJECT_DIR / "data" / "tickets.csv").read_bytes()
    assert upload(client, payload).status_code == 200
    queue = client.get("/")
    assert queue.status_code == 200
    assert queue.text.index("/review/T002") < queue.text.index("/review/T001")

    review = client.get("/review/T002")
    assert review.status_code == 200
    assert "Routing policy P1" in review.text
    assert "A core workflow is unavailable across multiple users or teams" in review.text
    assert '<option value="incident" selected>' in review.text

    form = {"reviewer": "Synthetic Reviewer", "queue": "needs-info", "reason": "Confirm the impact."}
    saved = client.post("/review/T002", data=form, follow_redirects=False)
    assert saved.status_code == 303
    assert saved.headers["location"] == "/review/T002"
    history = client.get(saved.headers["location"]).text
    for value in ("Suggested route", "incident", "Decision history", "needs-info",
                  "Synthetic Reviewer", "Confirm the impact.", "<time datetime="):
        assert value in history

    assert "T002" not in [item["ticket_id"] for item in client.get("/tickets").json()]
    dashboard = client.get("/").text
    assert "/review/T002" in dashboard.split("Recent decisions", 1)[1]
    assert client.get("/tickets/T002").json()["reviewer"] == "Synthetic Reviewer"
    assert client.post("/review/T002", data=form, follow_redirects=False).status_code == 303
    conflict = client.post("/review/T002", data={**form, "reviewer": "Different reviewer"})
    assert conflict.status_code == 409
    assert "Synthetic Reviewer" in conflict.text


def test_browser_review_rejects_cross_origin_and_escapes_ticket_text(client):
    assert upload(client, HEADER + b"A1,<script>alert(1)</script>,Duplicate charge\n").status_code == 200
    page = client.get("/review/A1").text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "<script>alert(1)</script>" not in page

    form = {"reviewer": "Reviewer", "queue": "billing", "reason": "Confirm the charge."}
    assert client.post("/review/A1", data=form, headers={"Origin": "https://example.test"}).status_code == 403
    invalid = client.post("/review/A1", data={**form, "reviewer": "   "})
    assert invalid.status_code == 422
    assert 'role="alert"' in invalid.text
    assert "Confirm the charge." in invalid.text
    assert client.get("/tickets/A1").json()["review_queue"] is None


def test_schema_upgrade_preserves_an_existing_review_without_a_reviewer(client, test_url):
    assert upload(client, HEADER + b"A1,Invoice,Duplicate charge\n").status_code == 200
    with psycopg.connect(test_url) as connection:
        connection.execute("ALTER TABLE review_decisions DROP COLUMN reviewer")
        connection.execute(
            "INSERT INTO review_decisions (ticket_id, queue, escalate, reason) VALUES (%s, %s, %s, %s)",
            ("A1", "billing", False, "Confirm the charge."),
        )
    db.init_schema(test_url)
    db.init_schema(test_url)
    assert "Unknown reviewer" in client.get("/review/A1").text
    assert client.get("/tickets/A1").json()["reviewer"] is None
    assert client.put(
        "/tickets/A1/review", json={"queue": "billing", "escalate": False, "reason": "Confirm the charge."}
    ).status_code == 200
