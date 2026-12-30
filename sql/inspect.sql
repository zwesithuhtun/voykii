-- Run in psql after the full refresh.
SELECT * FROM voykii.load_log ORDER BY run_id DESC LIMIT 3;
SELECT * FROM voykii.hotel_summary ORDER BY hotel;
SELECT * FROM voykii.quality;

-- How does the flagged share change with booking lead time?
WITH buckets AS (
    SELECT hotel, is_canceled,
           CASE WHEN lead_days < 8 THEN '01 | 0 to 7 days'
                WHEN lead_days < 31 THEN '02 | 8 to 30 days'
                WHEN lead_days < 91 THEN '03 | 31 to 90 days'
                ELSE '04 | 91 or more days' END AS lead_band
    FROM voykii.booking_detail
)
SELECT hotel, lead_band, count(*) AS bookings,
       round(100.0 * avg(is_canceled::int), 2) AS flagged_pct
FROM buckets
GROUP BY hotel, lead_band
ORDER BY hotel, lead_band;
