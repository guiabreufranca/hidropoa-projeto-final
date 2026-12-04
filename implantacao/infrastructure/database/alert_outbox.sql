CREATE TABLE IF NOT EXISTS alert_outbox (
    id BIGSERIAL PRIMARY KEY,
    event_key TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL,
    category TEXT NOT NULL,
    previous_state TEXT NOT NULL,
    new_state TEXT NOT NULL,
    payload JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sent_at TIMESTAMPTZ,

    CONSTRAINT valid_alert_transition
        CHECK (
            previous_state IN ('normal', 'alerta')
            AND new_state IN ('normal', 'alerta')
            AND previous_state <> new_state
        ),

    CONSTRAINT valid_outbox_status
        CHECK (status IN ('pending', 'processing', 'sent'))
);

CREATE INDEX IF NOT EXISTS idx_alert_outbox_pending
    ON alert_outbox (status, created_at)
    WHERE status = 'pending';
