import csv
import re
from io import StringIO
from typing import NamedTuple


class TicketInput(NamedTuple):
    ticket_id: str
    subject: str
    description: str


def parse_tickets(payload: bytes) -> list[TicketInput]:
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Save the CSV as UTF-8 and upload it again.") from exc

    reader = csv.reader(StringIO(text, newline=""), strict=True)
    tickets: list[TicketInput] = []
    try:
        if next(reader, None) != ["ticket_id", "subject", "description"]:
            raise ValueError("Line 1 must be ticket_id,subject,description.")

        for row in reader:
            if not row:
                continue
            line = reader.line_num
            if len(row) != 3:
                raise ValueError(f"Line {line} must contain exactly 3 columns.")
            ticket = TicketInput(*(value.strip() for value in row))
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", ticket.ticket_id):
                raise ValueError(f"Line {line} has an invalid ticket_id.")
            if not 1 <= len(ticket.subject) <= 200 or "\x00" in ticket.subject:
                raise ValueError(f"Line {line} needs a subject of 1 to 200 characters without null bytes.")
            if not 1 <= len(ticket.description) <= 5000 or "\x00" in ticket.description:
                raise ValueError(f"Line {line} needs a description of 1 to 5000 characters without null bytes.")
            tickets.append(ticket)
    except csv.Error as exc:
        raise ValueError(f"Malformed CSV near line {reader.line_num}: {exc}.") from exc

    if not tickets:
        raise ValueError("Add at least one ticket below the CSV header.")
    return tickets
