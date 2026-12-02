CREATE TABLE IF NOT EXISTS queues (
    name text PRIMARY KEY
);

INSERT INTO queues (name) VALUES
    ('access'), ('billing'), ('incident'), ('needs-info'), ('product-support')
ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id text PRIMARY KEY CHECK (ticket_id ~ '^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$'),
    subject text NOT NULL CHECK (char_length(btrim(subject)) BETWEEN 1 AND 200),
    description text NOT NULL CHECK (char_length(btrim(description)) BETWEEN 1 AND 5000),
    suggested_queue text NOT NULL REFERENCES queues (name),
    suggested_escalation boolean NOT NULL,
    policy_rule text NOT NULL CHECK (policy_rule ~ '^P[1-7]$'),
    imported_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS review_decisions (
    ticket_id text PRIMARY KEY REFERENCES tickets (ticket_id),
    queue text NOT NULL REFERENCES queues (name),
    escalate boolean NOT NULL,
    reason text NOT NULL CHECK (char_length(btrim(reason)) BETWEEN 1 AND 1000),
    decided_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE review_decisions ADD COLUMN IF NOT EXISTS reviewer text;

CREATE INDEX IF NOT EXISTS tickets_review_order_idx
    ON tickets (suggested_escalation DESC, imported_at, ticket_id);
