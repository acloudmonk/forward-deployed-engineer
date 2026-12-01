from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, UploadFile
from pydantic import BaseModel, StringConstraints

from . import db
from .importer import parse_tickets
from .routing import Queue

app = FastAPI(title="Support triage")
DatabaseURL = Annotated[str, Depends(db.database_url)]
MAX_CSV_BYTES = 256 * 1024


class ImportResult(BaseModel):
    inserted: int
    duplicates: int


class Ticket(BaseModel):
    ticket_id: str
    subject: str
    description: str
    suggested_queue: Queue
    suggested_escalation: bool
    policy_rule: str
    imported_at: datetime
    review_queue: Queue | None
    review_escalation: bool | None
    review_reason: str | None
    decided_at: datetime | None


class ReviewInput(BaseModel):
    queue: Queue
    escalate: bool
    reason: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000, pattern=r"^[^\x00]+$")
    ]


class ReviewDecision(ReviewInput):
    ticket_id: str
    decided_at: datetime


@app.post("/tickets/import", response_model=ImportResult)
def import_csv(file: UploadFile, url: DatabaseURL):
    payload = file.file.read(MAX_CSV_BYTES + 1)
    if len(payload) > MAX_CSV_BYTES:
        raise HTTPException(413, "Upload a CSV of 256 KiB or less.")
    try:
        tickets = parse_tickets(payload)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    try:
        inserted = db.store_tickets(url, tickets)
    except db.ConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    return ImportResult(inserted=inserted, duplicates=len(tickets) - inserted)


@app.get("/tickets", response_model=list[Ticket])
def list_pending(
    url: DatabaseURL,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return db.pending_tickets(url, limit, offset)


@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: str, url: DatabaseURL):
    ticket = db.find_ticket(url, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found.")
    return ticket


@app.put("/tickets/{ticket_id}/review", response_model=ReviewDecision)
def review_ticket(ticket_id: str, review: ReviewInput, url: DatabaseURL):
    try:
        decision = db.save_review(url, ticket_id, review.queue, review.escalate, review.reason)
    except db.ConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    if decision is None:
        raise HTTPException(404, "Ticket not found.")
    return decision
