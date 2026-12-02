"""Render the local analyst workflow with escaped ticket and policy text."""

from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.parse import quote

from .routing import Queue


POLICY = Path(__file__).resolve().parents[1] / "data" / "routing-policy.md"
STYLES = """
:root { color-scheme: light; font: 16px/1.55 system-ui, sans-serif; color: #192637; background: #f3f6fa; }
body { margin: 0; }
header { color: #fff; background: #14263f; padding: 1rem max(1.25rem, calc((100% - 66rem) / 2)); }
header a { color: inherit; font-weight: 750; text-decoration: none; }
main { max-width: 66rem; margin: auto; padding: 2rem 1.25rem 4rem; }
h1, h2 { line-height: 1.2; margin-top: 0; }
h1 { font-size: clamp(1.8rem, 4vw, 2.6rem); }
h2 { font-size: 1.25rem; }
a { color: #125599; }
a:focus-visible, button:focus-visible { outline: 3px solid #ca6b00; outline-offset: 3px; }
.grid { display: grid; gap: 1.25rem; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); align-items: start; }
.card { background: white; border: 1px solid #d7e0eb; border-radius: .7rem; padding: 1.25rem; margin: 0 0 1rem; }
.card > :last-child { margin-bottom: 0; }
li { margin: .65rem 0; }
ul { padding-left: 1.2rem; }
p { overflow-wrap: anywhere; }
.description { white-space: pre-wrap; }
.muted { color: #486075; }
.urgent, .error { color: #8c2025; font-weight: 650; }
nav { display: flex; gap: 1rem; }
label { display: block; font-weight: 650; margin-top: .8rem; }
input:not([type=checkbox]), select, textarea { box-sizing: border-box; width: 100%; border: 1px solid #8b9db0; border-radius: .35rem; padding: .55rem; margin-top: .25rem; font: inherit; }
button { background: #155999; color: white; border: 0; border-radius: .35rem; padding: .6rem 1rem; margin-top: 1rem; font: inherit; font-weight: 700; cursor: pointer; }
@media (max-width: 760px) { .grid { grid-template-columns: 1fr; } main { padding-top: 1.4rem; } }
"""


def text(value: object) -> str:
    return escape(str(value), quote=True)


def ticket_url(ticket_id: str) -> str:
    return "/review/" + quote(ticket_id, safe="")


def page(title: str, content: str) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{text(title)} | Support Triage</title><link rel="stylesheet" href="/review.css">
</head><body><header><a href="/">Support Triage</a></header>
<main>{content}</main></body></html>"""


@lru_cache(maxsize=1)
def policy_rules() -> dict[str, tuple[str, str, str]]:
    rules = {}
    for line in POLICY.read_text(encoding="utf-8").splitlines():
        if line.startswith("| P"):
            rule, queue, escalate, trigger = [column.strip() for column in line.strip("|").split("|")]
            rules[rule] = queue.strip("`"), escalate, trigger
    return rules


def ticket_links(tickets: list[dict], *, reviewed: bool) -> str:
    if not tickets:
        return "<p>No reviews recorded.</p>" if reviewed else "<p>No tickets awaiting review.</p>"
    items = []
    for ticket in tickets:
        queue = ticket["review_queue"] if reviewed else ticket["suggested_queue"]
        urgent = '<span class="urgent"> · Escalation suggested</span>' if (
            not reviewed and ticket["suggested_escalation"]
        ) else ""
        items.append(
            f'<li><a href="{ticket_url(ticket["ticket_id"])}">{text(ticket["subject"])}</a>'
            f'<br><span class="muted">{text(ticket["ticket_id"])} · {text(queue)}</span>{urgent}</li>'
        )
    return "<ul>" + "".join(items) + "</ul>"


def queue_page(pending: list[dict], reviewed: list[dict], offset: int, page_size: int, has_next: bool) -> str:
    previous = f'<a href="/?offset={max(0, offset - page_size)}">Previous tickets</a>' if offset else ""
    following = f'<a href="/?offset={offset + page_size}">Next tickets</a>' if has_next else ""
    return page("Review queue", f"""
<h1>Review queue</h1>
<div class="grid">
<section class="card"><h2>Pending tickets</h2>{ticket_links(pending, reviewed=False)}
<nav aria-label="Queue pages">{previous}{following}</nav></section>
<section class="card"><h2>Recent decisions</h2>{ticket_links(reviewed, reviewed=True)}</section>
</div>""")


def ticket_page(ticket: dict, values: dict | None = None, error: str | None = None) -> str:
    citation = ticket["policy_rule"]
    policy = policy_rules().get(citation)
    explanation = (
        f'<p>{text(policy[2])}</p><p class="muted">Policy queue {text(policy[0])} · Escalate {text(policy[1])}</p>'
        if policy else '<p class="error">The cited policy rule is unavailable.</p>'
    )
    original = (
        f'<p><strong>{text(ticket["suggested_queue"])}</strong> · '
        f'{"Escalate" if ticket["suggested_escalation"] else "Routine"}</p>'
    )
    alert = f'<p class="error" role="alert">{text(error)}</p>' if error else ""
    if ticket["decided_at"] is not None:
        decision = f"""<h2>Decision history</h2>
<p><strong>{text(ticket["review_queue"])}</strong> · {"Escalate" if ticket["review_escalation"] else "Routine"}</p>
<p class="description">{text(ticket["review_reason"])}</p>
<p class="muted">Reviewed by {text(ticket["reviewer"] or "Unknown reviewer")} ·
<time datetime="{text(ticket["decided_at"].isoformat())}">{text(ticket["decided_at"].isoformat())}</time></p>"""
    else:
        values = values if values is not None else {
            "queue": ticket["suggested_queue"], "escalate": ticket["suggested_escalation"],
            "reviewer": "", "reason": "",
        }
        options = "".join(
            f'<option value="{text(queue.value)}"{" selected" if values["queue"] == queue.value else ""}>'
            f'{text(queue.value)}</option>' for queue in Queue
        )
        checked = " checked" if values["escalate"] else ""
        decision = f"""<h2>Final decision</h2>
<form method="post" action="{ticket_url(ticket["ticket_id"])}">
<label for="reviewer">Reviewer name</label>
<input id="reviewer" name="reviewer" value="{text(values["reviewer"])}" required maxlength="100" autocomplete="name">
<label for="queue">Queue</label><select id="queue" name="queue">{options}</select>
<label><input type="checkbox" name="escalate" value="true"{checked}> Escalate to a lead</label>
<label for="reason">Reason for the decision</label>
<textarea id="reason" name="reason" rows="4" required maxlength="1000">{text(values["reason"])}</textarea>
<button type="submit">Record decision</button></form>"""
    return page(ticket["subject"], f"""
<p><a href="/">Back to review queue</a></p>
<p class="muted">{text(ticket["ticket_id"])}</p><h1>{text(ticket["subject"])}</h1>
<div class="grid"><div>
<section class="card"><h2>Ticket details</h2><p class="description">{text(ticket["description"])}</p></section>
<section class="card"><h2>Suggested route</h2>{original}
<h3>Routing policy {text(citation)}</h3>{explanation}</section></div>
<section class="card">{alert}{decision}</section></div>""")
