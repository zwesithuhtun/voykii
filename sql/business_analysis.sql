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