-- Q1: Total bookings by hotel type
SELECT hotel, COUNT(*) AS total_bookings
FROM voykii.booking_detail
GROUP BY hotel
ORDER BY total_bookings DESC;


-- Q2: Top 10 countries by booking volume
SELECT country, COUNT(*) AS total_bookings
FROM voykii.booking_detail
WHERE country <> 'Unknown'
GROUP BY country
ORDER BY total_bookings DESC
LIMIT 10;


-- Q3: Cancellation flag rate by hotel type
SELECT
    hotel,
    COUNT(*) AS total_bookings,
    COUNT(*) FILTER (WHERE is_canceled) AS flagged_bookings,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_canceled)
        / COUNT(*), 2
    ) AS cancellation_rate
FROM voykii.booking_detail
GROUP BY hotel
ORDER BY cancellation_rate DESC;

-- Q4: Booking volume by hotel and distribution channel
-- Include all reservation outcomes. Break ties by channel name.
SELECT
    h.hotel,
    c.channel,
    COUNT(*) AS total_bookings
FROM voykii.fact_bookings AS f
JOIN voykii.dim_hotel AS h
    ON f.hotel_id = h.hotel_id
JOIN voykii.dim_channel AS c
    ON f.channel_id = c.channel_id
GROUP BY h.hotel, c.channel
ORDER BY h.hotel, total_bookings DESC, c.channel;
