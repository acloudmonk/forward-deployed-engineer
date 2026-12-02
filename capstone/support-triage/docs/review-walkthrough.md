# Module 3 review walkthrough

This simulated walkthrough used the 24 synthetic tickets and an isolated PostgreSQL schema. It exercises the review flow through FastAPI's test client. No participant timing or human feedback was collected.

| Step | Observed result |
| --- | --- |
| Load the queue | Escalation suggestions appear ahead of routine tickets. |
| Open T002 | The ticket shows the incident suggestion, the escalation flag, and the text of policy rule P1. |
| Record a correction | The test chooses needs-info, turns off escalation, enters a reason and reviewer, and saves the decision. This is a workflow test of the correction path. |
| Reopen the decision | The screen shows the original incident suggestion alongside the saved queue, reason, reviewer, and timestamp. |

The pending queue removes a ticket as soon as its review is saved. In a pending-only view, a reviewer returning to the queue would lose the link to that decision. The queue now includes **Recent decisions**. The test returns to the queue and confirms that T002 remains directly reachable there after it leaves the pending list.

A human trial is still pending. Use a few synthetic tickets with a reviewer and record where they hesitate and what changes in response.
