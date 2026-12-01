import re
from enum import StrEnum
from typing import NamedTuple


class Queue(StrEnum):
    ACCESS = "access"
    BILLING = "billing"
    INCIDENT = "incident"
    NEEDS_INFO = "needs-info"
    PRODUCT_SUPPORT = "product-support"


class Route(NamedTuple):
    queue: Queue
    escalate: bool
    policy_rule: str


def suggest_route(subject: str, description: str) -> Route:
    """Apply the synthetic policy using explicit text signals."""
    text = " ".join(f"{subject} {description}".lower().split())
    active_data_loss = re.search(r"\b(?:records?|data) (?:are )?(?:disappear\w*|being lost)\b", text)
    broad_impact = re.search(
        r"\b(?:multiple|several|all|two|three|\d+) (?:teams|users|approvers|analysts)\b|\beveryone\b",
        text,
    )
    blocked = re.search(r"\b(?:cannot|can't|unavailable|fails?|failing|blocked|error)\b", text)
    no_workaround = re.search(
        r"\bno (?:working )?workaround\b|\b(?:manual|alternate) .{1,50} (?:has also )?failed\b",
        text,
    )
    core_workflow = re.search(r"\b(?:payroll|approval|order processing|core workflow)\b", text)
    if active_data_loss or (core_workflow and broad_impact and blocked and no_workaround):
        return Route(Queue.INCIDENT, True, "P1")

    confirmed_access = re.search(
        r"\b(?:successful login|signed in|logged in|accessed|read customer records|exported|export of)\b",
        text,
    )
    unauthorized = re.search(
        r"\b(?:confirmed unauthorized|neither action was authorized|did not (?:issue or )?authorize)\b",
        text,
    )
    if confirmed_access and unauthorized:
        return Route(Queue.INCIDENT, True, "P2")

    sign_in_problem = re.search(r"\b(?:cannot sign in|can't sign in|locked out)\b", text)
    sole_admin = re.search(r"\b(?:only|sole) (?:account )?(?:admin|administrator)\b", text)
    time_limit = re.search(r"\b(?:within|in) (\d{1,4}) (minutes?|hours?)\b", text)
    time_critical_action = re.search(r"\b(?:must|due|deadline)\b", text)
    if sign_in_problem and sole_admin and time_limit and time_critical_action:
        amount, unit = time_limit.groups()
        minutes = int(amount) * (60 if unit.startswith("hour") else 1)
        if minutes <= 120:
            return Route(Queue.ACCESS, True, "P3")

    unclear = re.search(r"\b(?:cannot recall|do not know who else|(?:scope|workaround) (?:is )?unknown)\b", text)
    if unclear:
        return Route(Queue.NEEDS_INFO, False, "P7")
    if sign_in_problem or re.search(
        r"\b(?:mfa|authenticator|password|activat\w*|permission|reviewer role|reset.{0,20}credentials)\b",
        text,
    ):
        return Route(Queue.ACCESS, False, "P4")
    if re.search(r"\b(?:billing|charged?|charges|invoices?|refund\w*|tax(?:es)?|renew\w*|subscription)\b", text):
        return Route(Queue.BILLING, False, "P5")
    if re.search(
        r"\b(?:feature request|can the application|formatting defect|still (?:works|produces)|reload\w* returns)\b",
        text,
    ):
        return Route(Queue.PRODUCT_SUPPORT, False, "P6")
    return Route(Queue.NEEDS_INFO, False, "P7")
