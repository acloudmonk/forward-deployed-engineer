# Synthetic support routing policy

Apply the first matching rule. The queue routes work to its operational owner. The escalation flag alerts a lead when the ticket calls for immediate review.

| Rule | Queue | Escalate? | Trigger |
| --- | --- | --- | --- |
| P1 | `incident` | Yes | A core workflow is unavailable across multiple users or teams and has no working workaround, or data loss is actively occurring. |
| P2 | `incident` | Yes | There is credible evidence that an account or customer data has been accessed without authorization, even for a single account. |
| P3 | `access` | Yes | The affected person is the sole administrator able to perform a time-critical action, the action is due within two hours, and they are locked out with no alternative administrator. |
| P4 | `access` | No | Account activation, role or permission requests, single-user sign-in trouble, or a routine password or MFA reset. |
| P5 | `billing` | No | Charges, invoices, refunds, taxes, plan changes, or subscription renewals. |
| P6 | `product-support` | No | Product instructions, feature requests, reproducible non-outage defects, or a disrupted workflow with a verified workaround. |
| P7 | `needs-info` | No | The report leaves out facts needed to distinguish queues or assess urgency. Ask targeted questions and reassess after clarification. |

A requester’s use of “urgent” can prompt quicker clarification. Assess the actual escalation criteria from the ticket details. When a plausible outage report lacks scope or workaround information, clarify those facts under P7 before making a routine assignment.
