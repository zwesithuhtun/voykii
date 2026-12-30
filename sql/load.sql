-- Replace one snapshot in a transaction. The log retains previous successful runs.
TRUNCATE fact_bookings, dim_date, dim_hotel, dim_channel, dim_country;

INSERT INTO dim_hotel
SELECT row_number() OVER (ORDER BY hotel), hotel FROM (SELECT DISTINCT hotel FROM stage) h;
INSERT INTO dim_country
SELECT row_number() OVER (ORDER BY country), country FROM (SELECT DISTINCT country FROM stage) c;
INSERT INTO dim_channel
SELECT row_number() OVER (ORDER BY channel), channel FROM (SELECT DISTINCT channel FROM stage) ch;
INSERT INTO dim_date
SELECT DISTINCT arrival, date_trunc('month',arrival)::date FROM stage;

INSERT INTO fact_bookings (source_row, hotel_id, country_id, channel_id, arrival,
    lead_days, status, is_canceled, children_missing, agent_missing, repeat_candidate,
    total_guests, total_nights, adr)
SELECT s.source_row, h.hotel_id, c.country_id, ch.channel_id, s.arrival,
       s.lead_days, s.status, s.is_canceled, s.children_missing, s.agent_missing,
       s.repeat_candidate, s.total_guests, s.total_nights, s.adr
FROM stage s
JOIN dim_hotel h USING (hotel)
JOIN dim_country c USING (country)
JOIN dim_channel ch USING (channel);
