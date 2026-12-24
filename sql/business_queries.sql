-- ============================================================
-- PROJECT: UBER RIDE ANALYTICS
-- ANALYSIS PERIOD: JANUARY 2024 - DECEMBER 2025
-- DATABASE: SQLite
-- TOTAL BUSINESS QUESTIONS: 30
-- ============================================================


-- ============================================================
-- SECTION 1: OPERATIONS ANALYSIS
-- ============================================================


-- Q01 | What are total, completed and lost bookings
--       and completion rate?

SELECT
    COUNT(*) AS total,
    SUM(booking_status = 'Completed') AS completed,
    SUM(booking_status <> 'Completed') AS lost,
    ROUND(
        100.0 * SUM(booking_status = 'Completed') / COUNT(*),
        2
    ) AS completion_pct
FROM uber_master;


-- Q02 | How are bookings distributed by status?

SELECT
    booking_status,
    COUNT(*) AS bookings,
    ROUND(
        100.0 * COUNT(*) / (
            SELECT COUNT(*)
            FROM uber_master
        ),
        2
    ) AS pct
FROM uber_master
GROUP BY booking_status
ORDER BY bookings DESC;


-- Q03 | How do monthly bookings, completed rides
--       and revenue trend?

SELECT
    month,
    COUNT(*) AS bookings,
    SUM(booking_status = 'Completed') AS completed,
    SUM(completed_revenue) AS revenue
FROM uber_master
GROUP BY month
ORDER BY month;


-- Q04 | How do quarterly completed bookings
--       and revenue compare?

SELECT
    quarter,
    SUM(booking_status = 'Completed') AS completed,
    SUM(completed_revenue) AS revenue
FROM uber_master
GROUP BY quarter
ORDER BY quarter;


-- Q05 | Which hours have the highest demand and loss rate?

SELECT
    hour,
    COUNT(*) AS bookings,
    ROUND(
        100.0 * AVG(booking_status <> 'Completed'),
        2
    ) AS loss_pct
FROM uber_master
GROUP BY hour
ORDER BY bookings DESC;


-- Q06 | Which weekdays have the highest demand?

SELECT
    STRFTIME('%w', date) AS weekday_sunday_0,
    COUNT(*) AS bookings
FROM uber_master
GROUP BY STRFTIME('%w', date)
ORDER BY bookings DESC;


-- ============================================================
-- SECTION 2: FLEET MANAGEMENT ANALYSIS
-- ============================================================


-- Q07 | What is the vehicle-level booking, revenue
--       and contribution breakdown?

SELECT
    v.vehicle_type,
    COUNT(*) AS bookings,
    SUM(b.booking_status = 'Completed') AS completed,
    SUM(
        CASE
            WHEN b.booking_status = 'Completed'
                THEN r.booking_value
            ELSE 0
        END
    ) AS revenue,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN b.booking_status = 'Completed'
                    THEN r.booking_value
                ELSE 0
            END
        ) / (
            SELECT SUM(completed_revenue)
            FROM uber_master
        ),
        2
    ) AS revenue_share_pct
FROM bookings AS b
INNER JOIN vehicles AS v
    ON b.vehicle_id = v.vehicle_id
LEFT JOIN ride_details AS r
    ON b.booking_id = r.booking_id
GROUP BY v.vehicle_type
ORDER BY revenue DESC;


-- Q08 | Which vehicles have the lowest completion rate?

SELECT
    vehicle_type,
    COUNT(*) AS bookings,
    ROUND(
        100.0 * AVG(booking_status = 'Completed'),
        2
    ) AS completion_pct
FROM uber_master
GROUP BY vehicle_type
ORDER BY completion_pct ASC;


-- Q09 | What are completed distance totals
--       and averages by vehicle?

SELECT
    vehicle_type,
    ROUND(SUM(ride_distance), 2) AS total_km,
    ROUND(AVG(ride_distance), 2) AS avg_km,
    COUNT(ride_distance) AS measured_rides
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY vehicle_type
ORDER BY total_km DESC;


-- Q10 | Which vehicles have the highest
--       no-driver-found rate?

SELECT
    vehicle_type,
    SUM(booking_status = 'No Driver Found') AS no_driver,
    ROUND(
        100.0 * AVG(booking_status = 'No Driver Found'),
        2
    ) AS pct
FROM uber_master
GROUP BY vehicle_type
ORDER BY pct DESC;


-- ============================================================
-- SECTION 3: FINANCIAL AND REVENUE ANALYSIS
-- ============================================================


-- Q11 | What are completed revenue, average fare
--       and recorded incomplete booking value?

SELECT
    SUM(completed_revenue) AS revenue,
    ROUND(
        AVG(
            CASE
                WHEN booking_status = 'Completed'
                    THEN booking_value
            END
        ),
        2
    ) AS avg_fare,
    SUM(
        CASE
            WHEN booking_status = 'Incomplete'
                THEN booking_value
            ELSE 0
        END
    ) AS incomplete_value
FROM uber_master;


-- Q12 | Which payment methods generate
--       the most completed revenue?

SELECT
    payment_method,
    COUNT(*) AS completed,
    SUM(booking_value) AS revenue
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY payment_method
ORDER BY revenue DESC;


-- Q13 | Which customers generate the most
--       completed revenue?

SELECT
    customer_id,
    COUNT(*) AS rides,
    SUM(booking_value) AS revenue
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY customer_id
ORDER BY
    revenue DESC,
    customer_id ASC
LIMIT 20;


-- Q14 | What is the month-over-month revenue growth?

WITH monthly AS (
    SELECT
        month,
        SUM(completed_revenue) AS revenue
    FROM uber_master
    GROUP BY month
),

prev AS (
    SELECT
        *,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_revenue
    FROM monthly
)

SELECT
    *,
    ROUND(
        100.0 * (revenue - previous_revenue)
        / NULLIF(previous_revenue, 0),
        2
    ) AS growth_pct
FROM prev;


-- Q15 | How does annual completed revenue compare?

SELECT
    SUBSTR(date, 1, 4) AS year,
    SUM(completed_revenue) AS revenue,
    SUM(booking_status = 'Completed') AS completed
FROM uber_master
GROUP BY SUBSTR(date, 1, 4)
ORDER BY year ASC;


-- Q16 | What is completed booking value
--       per measured kilometer by vehicle?

SELECT
    vehicle_type,
    ROUND(
        SUM(booking_value)
        / NULLIF(SUM(ride_distance), 0),
        2
    ) AS value_per_km
FROM uber_master
WHERE booking_status = 'Completed'
    AND ride_distance > 0
GROUP BY vehicle_type;


-- ============================================================
-- SECTION 4: CUSTOMER EXPERIENCE AND RIDER ANALYSIS
-- ============================================================


-- Q17 | Why do customers cancel their bookings?

SELECT
    e.reason_for_cancelling_by_customer AS reason,
    COUNT(*) AS cancellations
FROM bookings AS b
INNER JOIN ride_exceptions AS e
    ON b.booking_id = e.booking_id
WHERE b.booking_status = 'Cancelled by Customer'
GROUP BY e.reason_for_cancelling_by_customer
ORDER BY cancellations DESC;


-- Q18 | Why do drivers cancel their bookings?

SELECT
    driver_cancellation_reason AS reason,
    COUNT(*) AS cancellations
FROM uber_master
WHERE booking_status = 'Cancelled by Driver'
GROUP BY driver_cancellation_reason
ORDER BY cancellations DESC;


-- Q19 | Why are rides incomplete?

SELECT
    incomplete_rides_reason AS reason,
    COUNT(*) AS rides
FROM uber_master
WHERE booking_status = 'Incomplete'
GROUP BY incomplete_rides_reason
ORDER BY rides DESC;


-- Q20 | How do monthly cancellations trend?

SELECT
    month,
    SUM(
        booking_status = 'Cancelled by Customer'
    ) AS customer_cancel,
    SUM(
        booking_status = 'Cancelled by Driver'
    ) AS driver_cancel
FROM uber_master
GROUP BY month
ORDER BY month;


-- Q21 | How do first-time, returning
--       and regular riders compare?

WITH counts AS (
    SELECT
        customer_id,
        COUNT(*) AS rides
    FROM uber_master
    WHERE booking_status = 'Completed'
    GROUP BY customer_id
),

segments AS (
    SELECT
        CASE
            WHEN rides = 1 THEN 'First-time'
            WHEN rides <= 4 THEN 'Returning'
            ELSE 'Regular'
        END AS segment,
        rides
    FROM counts
)

SELECT
    segment,
    COUNT(*) AS customers,
    SUM(rides) AS completed
FROM segments
GROUP BY segment;


-- Q22 | What are average customer and driver
--       ratings by vehicle?

SELECT
    vehicle_type,
    ROUND(AVG(customer_rating), 2) AS avg_customer_rating,
    ROUND(AVG(driver_ratings), 2) AS avg_driver_rating,
    COUNT(customer_rating) AS customer_rating_count,
    COUNT(driver_ratings) AS driver_rating_count
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY vehicle_type;


-- Q23 | How do quarterly cancellations trend?

SELECT
    quarter,
    SUM(
        booking_status = 'Cancelled by Customer'
    ) AS customer_cancel,
    SUM(
        booking_status = 'Cancelled by Driver'
    ) AS driver_cancel
FROM uber_master
GROUP BY quarter
ORDER BY quarter;


-- ============================================================
-- SECTION 5: LOCATION AND DEMAND ANALYSIS
-- ============================================================


-- Q24 | Which pickup locations receive the most requests?

SELECT
    l.location_name,
    COUNT(*) AS bookings
FROM bookings AS b
INNER JOIN locations AS l
    ON b.pickup_id = l.location_id
GROUP BY l.location_name
ORDER BY
    bookings DESC,
    l.location_name ASC
LIMIT 15;


-- Q25 | Which drop locations are the most popular?

SELECT
    drop_location,
    COUNT(*) AS bookings
FROM uber_master
GROUP BY drop_location
ORDER BY
    bookings DESC,
    drop_location ASC
LIMIT 15;


-- Q26 | Which pickup areas have the most
--       no-driver-found incidents?

SELECT
    pickup_location,
    COUNT(*) AS bookings,
    SUM(
        booking_status = 'No Driver Found'
    ) AS no_driver,
    ROUND(
        100.0 * AVG(booking_status = 'No Driver Found'),
        2
    ) AS no_driver_pct
FROM uber_master
GROUP BY pickup_location
ORDER BY no_driver DESC
LIMIT 15;


-- Q27 | Which pickup-drop routes have
--       the most completed rides?

SELECT
    pickup_location,
    drop_location,
    COUNT(*) AS completed
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY
    pickup_location,
    drop_location
ORDER BY
    completed DESC,
    pickup_location ASC,
    drop_location ASC
LIMIT 20;


-- Q28 | How does monthly completed distance change?

SELECT
    month,
    ROUND(SUM(ride_distance), 2) AS total_km,
    ROUND(AVG(ride_distance), 2) AS avg_km
FROM uber_master
WHERE booking_status = 'Completed'
GROUP BY month
ORDER BY month;


-- Q29 | Which pickup areas and hours are the busiest?

SELECT
    pickup_location,
    hour,
    COUNT(*) AS bookings
FROM uber_master
GROUP BY
    pickup_location,
    hour
ORDER BY
    bookings DESC,
    pickup_location ASC,
    hour ASC
LIMIT 20;


-- ============================================================
-- SECTION 6: CUSTOMER PAYMENT BEHAVIOUR ANALYSIS
-- ============================================================


-- Q30 | How do payment methods differ among rides
--       with recorded payment data?

SELECT
    payment_method,
    booking_status,
    COUNT(*) AS bookings
FROM uber_master
WHERE payment_method IS NOT NULL
GROUP BY
    payment_method,
    booking_status
ORDER BY
    payment_method ASC,
    booking_status ASC;

