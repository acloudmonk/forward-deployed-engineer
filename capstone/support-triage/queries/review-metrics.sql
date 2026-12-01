-- Queue volume by final decision. Unreviewed tickets do not contribute.
SELECT q.name AS queue,
       count(r.ticket_id) AS reviewed_tickets,
       percentile_cont(0.5) WITHIN GROUP (
           ORDER BY extract(epoch FROM r.decided_at - t.imported_at)
       ) AS median_seconds_to_decision
FROM queues AS q
LEFT JOIN review_decisions AS r ON r.queue = q.name
LEFT JOIN tickets AS t ON t.ticket_id = r.ticket_id
GROUP BY q.name
ORDER BY q.name;
