CREATE TABLE IF NOT EXISTS monitoring_snapshots (
    id BIGSERIAL PRIMARY KEY,
    collection_id UUID NOT NULL,
    source TEXT NOT NULL,
    city TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    forecast_at TIMESTAMPTZ NOT NULL,
    temperature_c DOUBLE PRECISION,
    precipitation_mm DOUBLE PRECISION,
    precipitation_probability_percent DOUBLE PRECISION
);

CREATE INDEX IF NOT EXISTS idx_snapshots_city_time
ON monitoring_snapshots (city, forecast_at DESC);

CREATE TABLE IF NOT EXISTS alert_subscriptions (
    id BIGSERIAL PRIMARY KEY,
    city TEXT NOT NULL,
    category TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    email TEXT,
    phone TEXT,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (email IS NOT NULL OR phone IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS weather_alert_state (
    id BIGSERIAL PRIMARY KEY,
    city TEXT NOT NULL,
    category TEXT NOT NULL,
    state_code TEXT NOT NULL DEFAULT 'unknown',
    last_event_key TEXT,
    last_alert_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (city, category)
);

CREATE TABLE IF NOT EXISTS collector_ha_control (
    id INTEGER PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    last_success TIMESTAMPTZ,
    last_instance TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO collector_ha_control (id)
VALUES (1)
ON CONFLICT (id) DO NOTHING;
