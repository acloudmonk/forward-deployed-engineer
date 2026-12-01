# Customer brief

## Discovery context

**Simulated walkthrough, 1 December 2026.** The assumed customer is a small B2B software operations team. The queue analyst handles intake, the duty lead owns urgent escalations and routing policy, and the operations manager decides whether a pilot should expand. These roles and the workflow below are assumptions to validate with a practitioner.

| Discovery question | Scenario evidence |
| --- | --- |
| Walk through a recent ticket that took longer than usual. | A payroll approval report needed a second exchange because its scope and possible workaround were unknown. |
| What information changes the decision? | The number of affected users, whether a workaround works, and the deadline when the sole administrator is locked out. |
| Which routing mistake costs the most? | Missing an urgent outage, active data loss, or confirmed unauthorized access can delay the duty lead's response. |
| Who can confirm a policy change? | The assumed duty lead approves routing changes and gives analysts the policy version to use. |

## Current workflow

```text
Ticket arrives → Analyst reads ticket and looks up policy
  ├─ Enough information → Select queue and escalation flag → Record decision
  └─ Missing information → Ask targeted question → Reassess after reply
```

The first-pass decision ends when the analyst records a route or submits a clarification request. Time waiting for the customer's reply belongs to a separate turnaround measure. See the [baseline protocol](baseline.md) and [routing policy](../data/routing-policy.md).

## Pilot scope

Use CSV intake and synthetic tickets for billing, account access, product support, incidents, and cases that need more information. Show the proposed queue, escalation flag, and policy rule to an analyst, who records the final decision. Start with a local trial. Customer-facing replies, automatic routing, and production data are outside the pilot scope.

The duty lead adjudicates disputed labels. The operations manager reviews the pilot results and decides whether to run a supervised trial with real users.

## Proposed success criteria

These thresholds are hypotheses for the pilot. Agree on them with a practitioner before using them to make a rollout decision.

| Measure | Proposed criterion |
| --- | --- |
| Median active first-pass time | At least 20% lower with assistance on matched cases. |
| Queue accuracy | At least as high as the unaided pass on the matched cases. |
| Urgent escalations | Zero missed escalations in the trial. Report the count of escalation cases. |
| Policy support | Every accepted recommendation cites a rule that applies to the ticket. |

Pause the trial if it misses an urgent escalation or prevents the analyst from recording a manual decision. Before extending it, confirm where time is actually spent, who owns the policy, and which escalation thresholds the team uses.
