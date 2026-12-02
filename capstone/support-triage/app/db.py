import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from .importer import TicketInput
from .routing import Queue, suggest_route

TICKET_DETAILS = """
SELECT t.*, r.queue AS review_queue, r.escalate AS review_escalation,
       r.reason AS review_reason, r.decided_at, r.reviewer
FROM tickets AS t
LEFT JOIN review_decisions AS r USING (ticket_id)
"""


class ConflictError(ValueError):
    pass


def database_url() -> str:
    return os.environ["DATABASE_URL"]


def init_schema(url: str) -> None:
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with psycopg.connect(url) as connection:
        connection.execute(schema)


def store_tickets(url: str, tickets: list[TicketInput]) -> int:
    inserted = 0
    with psycopg.connect(url, row_factory=dict_row) as connection:
        # Lock unique keys in a consistent order across overlapping imports.
        for ticket in sorted(tickets, key=lambda item: item.ticket_id):
            route = suggest_route(ticket.subject, ticket.description)
            result = connection.execute(
                """
                INSERT INTO tickets (ticket_id, subject, description, suggested_queue,
                                     suggested_escalation, policy_rule)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (ticket_id) DO NOTHING
                """,
                (*ticket, *route),
            )
            if result.rowcount == 1:
                inserted += 1
                continue

            existing = connection.execute(
                "SELECT subject, description FROM tickets WHERE ticket_id = %s",
                (ticket.ticket_id,),
            ).fetchone()
            if existing != {"subject": ticket.subject, "description": ticket.description}:
                raise ConflictError(f"Ticket {ticket.ticket_id} already exists with different content.")
    return inserted


def pending_tickets(url: str, limit: int, offset: int) -> list[dict]:
    with psycopg.connect(url, row_factory=dict_row) as connection:
        return connection.execute(
            TICKET_DETAILS + """
            WHERE r.ticket_id IS NULL
            ORDER BY t.suggested_escalation DESC, t.imported_at, t.ticket_id
            LIMIT %s OFFSET %s
            """,
            (limit, offset),
        ).fetchall()


def recent_reviews(url: str, limit: int = 10) -> list[dict]:
    with psycopg.connect(url, row_factory=dict_row) as connection:
        return connection.execute(
            TICKET_DETAILS + "WHERE r.ticket_id IS NOT NULL ORDER BY r.decided_at DESC, t.ticket_id LIMIT %s",
            (limit,),
        ).fetchall()


def find_ticket(url: str, ticket_id: str) -> dict | None:
    with psycopg.connect(url, row_factory=dict_row) as connection:
        return connection.execute(TICKET_DETAILS + "WHERE t.ticket_id = %s", (ticket_id,)).fetchone()


def save_review(
    url: str, ticket_id: str, queue: Queue, escalate: bool, reason: str, reviewer: str | None = None
) -> dict | None:
    with psycopg.connect(url, row_factory=dict_row) as connection:
        connection.execute(
            """
            INSERT INTO review_decisions (ticket_id, queue, escalate, reason, reviewer)
            SELECT ticket_id, %s, %s, %s, %s FROM tickets WHERE ticket_id = %s
            ON CONFLICT (ticket_id) DO NOTHING
            """,
            (queue, escalate, reason, reviewer, ticket_id),
        )
        decision = connection.execute(
            "SELECT * FROM review_decisions WHERE ticket_id = %s", (ticket_id,),
        ).fetchone()
        if decision and (decision["queue"], decision["escalate"], decision["reason"], decision["reviewer"]) != (
            queue, escalate, reason, reviewer
        ):
            raise ConflictError(f"Ticket {ticket_id} already has a different review decision.")
        return decision


if __name__ == "__main__":
    init_schema(database_url())
