import csv
from pathlib import Path

import pytest

from app.importer import parse_tickets
from app.routing import Queue, Route, suggest_route

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_fixture_routes_agree_with_policy_answer_key():
    tickets = parse_tickets((DATA_DIR / "tickets.csv").read_bytes())
    with (DATA_DIR / "expected-routes.csv").open(newline="", encoding="utf-8") as file:
        expected = {
            row["ticket_id"]: Route(Queue(row["expected_queue"]), row["escalate"] == "true", row["policy_rule"])
            for row in csv.DictReader(file)
        }
    assert len(tickets) == 24
    assert {ticket.ticket_id for ticket in tickets} == expected.keys()
    for ticket in tickets:
        assert suggest_route(ticket.subject, ticket.description) == expected[ticket.ticket_id], ticket.ticket_id


@pytest.mark.parametrize("hours, expected", [(2, True), (3, False)])
def test_sole_admin_deadline_boundary(hours, expected):
    route = suggest_route("Locked out", f"I am the sole administrator and must release payroll in {hours} hours.")
    assert route.queue == Queue.ACCESS
    assert route.escalate is expected


def test_generic_urgency_does_not_determine_the_route():
    assert suggest_route("Urgent", "Please help now.") == Route(Queue.NEEDS_INFO, False, "P7")
