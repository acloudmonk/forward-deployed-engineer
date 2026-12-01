# Manual triage baseline

## Reproduce the pass

1. Open the [routing policy](../data/routing-policy.md) and work through tickets `T001`–`T010` in [the raw fixtures](../data/tickets.csv). Keep the answer key closed until scoring.
2. Start timing each ticket when you read its subject. Stop when you record the queue, escalation flag, and policy rule, or submit a clarification request. Record policy lookup time and exclude time waiting for any customer response.
3. Record an answer and active seconds for every case. Open the [answer key](../data/expected-routes.csv) afterward and score queue accuracy and missed urgent escalations. Count `needs-info` as a valid first-pass decision when supported by the policy.
4. For the later assisted comparison, use matched cases of similar difficulty. Alternate the order of unaided and assisted passes across participants where possible. Record case count and order, and disclose any repeated cases.

| Ticket ID | Chosen queue | Escalate? | Policy rule | Active seconds | Lookup or uncertainty |
| --- | --- | --- | --- | ---: | --- |
| | | | | | |

For the human session, record the date, participant role, ticket IDs, and conditions. Report median active seconds, correct queues over tickets attempted, and missed escalations over expected urgent cases.

## Simulated rehearsal

On 1 December 2026, Codex made a text-only pass through the first ten tickets. The wall-clock interval from displaying the tickets and policy to recording all decisions was approximately **7 seconds**. The same assistant authored the labels and saw them before the pass. This rehearsal checked fixture usability and the scoring procedure. The human timing fields remain open for an independent session.

| Ticket | Chosen queue | Escalate? | Rule | Evidence used |
| --- | --- | --- | --- | --- |
| T001 | `billing` | No | P5 | Duplicate subscription charge |
| T002 | `incident` | Yes | P1 | Payroll exports blocked across three teams with no workaround |
| T003 | `access` | No | P4 | One user affected and an administrator retains access |
| T004 | `needs-info` | No | P7 | Ask what fails, who is affected, and whether there is a workaround |
| T005 | `product-support` | No | P6 | Request for a scheduled-report feature |
| T006 | `access` | Yes | P3 | Sole authorized administrator locked out with 75 minutes left |
| T007 | `incident` | Yes | P2 | Account owner confirmed unauthorized login and export |
| T008 | `product-support` | No | P6 | Scheduled export is a verified workaround |
| T009 | `billing` | No | P5 | Subscription renewal plan discrepancy |
| T010 | `needs-info` | No | P7 | Ask which approvers are affected and what alternate path exists |

The rehearsal matched the answer key on 10 of 10 queues and 10 of 10 policy rules. It missed 0 of 3 urgent escalations. The two clarification cases indicate that the first UI should support a `needs-info` decision and show which routing facts are missing.
