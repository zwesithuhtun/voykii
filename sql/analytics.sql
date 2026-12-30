-- Count the source flag and the two final outcomes separately.
CREATE OR REPLACE VIEW booking_detail AS
SELECT b.*, h.hotel, c.country, ch.channel, d.arrival_month,
       CASE WHEN b.status = 'check-out' AND b.adr >= 0 AND b.total_nights > 0
            THEN b.adr * b.total_nights END AS estimated_value
FROM fact_bookings b
JOIN dim_hotel h USING (hotel_id)
JOIN dim_country c USING (country_id)
JOIN dim_channel ch USING (channel_id)
JOIN dim_date d USING (arrival);

CREATE OR REPLACE VIEW hotel_summary AS
SELECT hotel, count(*) AS bookings,
       count(*) FILTER (WHERE is_canceled) AS flagged,
       round(100.0 * avg(is_canceled::int), 2) AS flagged_pct,
       count(*) FILTER (WHERE status = 'canceled') AS cancellations,
       count(*) FILTER (WHERE status = 'no-show') AS no_shows,
       count(estimated_value) AS valued_stays, sum(estimated_value) AS estimated_value
FROM booking_detail GROUP BY hotel;

CREATE OR REPLACE VIEW monthly AS
SELECT arrival_month, hotel, count(*) AS bookings,
       count(*) FILTER (WHERE status='check-out') AS checked_out,
       round(100.0 * avg(is_canceled::int), 2) AS flagged_pct,
       sum(estimated_value) AS estimated_value
FROM booking_detail GROUP BY arrival_month, hotel;

CREATE OR REPLACE VIEW channel_mix AS
SELECT channel, count(*) AS bookings, round(avg(lead_days), 1) AS mean_lead_days,
       round(100.0 * avg(is_canceled::int), 2) AS flagged_pct
FROM booking_detail GROUP BY channel;

CREATE OR REPLACE VIEW country_mix AS
SELECT country, count(*) AS bookings,
       count(*) FILTER (WHERE status='check-out') AS checked_out
FROM booking_detail GROUP BY country;

CREATE OR REPLACE VIEW quality AS
SELECT count(*) AS records,
       count(*) FILTER (WHERE country='Unknown') AS country_unknown,
       count(*) FILTER (WHERE children_missing) AS children_missing,
       count(*) FILTER (WHERE agent_missing) AS agent_missing,
       count(*) FILTER (WHERE total_guests=0) AS zero_guests,
       count(*) FILTER (WHERE total_nights=0) AS zero_nights,
       count(*) FILTER (WHERE adr<0) AS negative_adr,
       count(*) FILTER (WHERE repeat_candidate) AS repeat_candidates,
       count(*) FILTER (WHERE is_canceled <> (status <> 'check-out')) AS status_mismatch
FROM booking_detail;
