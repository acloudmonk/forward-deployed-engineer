from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, StringConstraints, ValidationError

from . import db, review_ui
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
    reviewer: str | None
    decided_at: datetime | None


class ReviewInput(BaseModel):
    queue: Queue
    escalate: bool
    reason: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000, pattern=r"^[^\x00]+$")
    ]


    reviewer: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00]+$")
    ] | None = None


class ReviewDecision(ReviewInput):
    ticket_id: str
    decided_at: datetime


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def review_queue(url: DatabaseURL, offset: Annotated[int, Query(ge=0)] = 0):
    page_size = 25
    rows = db.pending_tickets(url, page_size + 1, offset)
    return review_ui.queue_page(rows[:page_size], db.recent_reviews(url), offset, page_size, len(rows) > page_size)


@app.get("/review.css", include_in_schema=False)
def review_styles():
    return Response(review_ui.STYLES, media_type="text/css")


@app.get("/review/{ticket_id}", response_class=HTMLResponse, include_in_schema=False)
def review_page(ticket_id: str, url: DatabaseURL):
    ticket = db.find_ticket(url, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found.")
    return review_ui.ticket_page(ticket)


@app.post("/review/{ticket_id}", response_class=HTMLResponse, include_in_schema=False)
def submit_review(
    ticket_id: str, url: DatabaseURL, request: Request,
    queue: Annotated[str, Form()], reason: Annotated[str, Form()],
    reviewer: Annotated[str, Form()], escalate: Annotated[bool, Form()] = False,
):
    origin = request.headers.get("origin")
    if origin is not None and origin != str(request.base_url).rstrip("/"):
        raise HTTPException(403, "Review forms must be submitted from this site.")

    ticket = db.find_ticket(url, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found.")
    fields = {"queue": queue, "escalate": escalate, "reason": reason, "reviewer": reviewer}
    try:
        review = ReviewInput.model_validate(fields)
    except ValidationError:
        return HTMLResponse(
            review_ui.ticket_page(ticket, fields, "Enter a reviewer, a valid queue, and a reason within the field limits."),
            status_code=422,
        )
    try:
        db.save_review(url, ticket_id, review.queue, review.escalate, review.reason, review.reviewer)
    except db.ConflictError as error:
        return HTMLResponse(
            review_ui.ticket_page(db.find_ticket(url, ticket_id) or ticket, error=str(error)),
            status_code=409,
        )
    return RedirectResponse(review_ui.ticket_url(ticket_id), status_code=303)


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
        decision = db.save_review(url, ticket_id, review.queue, review.escalate, review.reason, review.reviewer)
    except db.ConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    if decision is None:
        raise HTTPException(404, "Ticket not found.")
    return decision
