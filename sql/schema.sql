-- All names are resolved inside the schema selected by the Python loader.
CREATE TABLE IF NOT EXISTS dim_hotel (
    hotel_id int PRIMARY KEY,
    hotel text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_country (
    country_id int PRIMARY KEY,
    country text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_channel (
    channel_id int PRIMARY KEY,
    channel text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS dim_date (
    arrival date PRIMARY KEY,
    arrival_month date NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_bookings (
    source_row int PRIMARY KEY,
    hotel_id int NOT NULL REFERENCES dim_hotel,
    country_id int NOT NULL REFERENCES dim_country,
    channel_id int NOT NULL REFERENCES dim_channel,
    arrival date NOT NULL REFERENCES dim_date,
    lead_days int NOT NULL CHECK (lead_days >= 0),
    status text NOT NULL CHECK (status IN ('check-out','canceled','no-show')),
    is_canceled boolean NOT NULL,
    children_missing boolean NOT NULL,
    agent_missing boolean NOT NULL,
    repeat_candidate boolean NOT NULL,
    total_guests int CHECK (total_guests >= 0),
    total_nights int NOT NULL CHECK (total_nights >= 0),
    adr numeric(14,2) NOT NULL,
    CHECK (children_missing = (total_guests IS NULL))
);
CREATE INDEX IF NOT EXISTS booking_arrival_idx ON fact_bookings (arrival);
CREATE TABLE IF NOT EXISTS load_log (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loaded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    source_sha256 text NOT NULL,
    records int NOT NULL,
    canceled_flags int NOT NULL
);
CREATE TEMP TABLE stage (
    source_row int PRIMARY KEY, repeat_candidate boolean, hotel text, channel text,
    country text, arrival date, lead_days int, status text, is_canceled boolean,
    children_missing boolean, agent_missing boolean, total_guests int, total_nights int,
    adr numeric(14,2)
) ON COMMIT DROP;
