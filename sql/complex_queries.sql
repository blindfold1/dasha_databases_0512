-- Complex selection: Users who booked Studio A with tracks > 200 seconds (subquery)
SELECT u.email, u.first_name, u.last_name
FROM Users u
WHERE u.user_id IN (
    SELECT b.user_id
    FROM Bookings b
    JOIN Studios s ON b.studio_id = s.studio_id
    JOIN Tracks t ON t.booking_id = b.booking_id
    WHERE s.name = 'Studio A'
    AND t.duration > 200
);

-- Complex selection with multiple conditions (date range, cost, IN list)
SELECT b.booking_id, u.email, s.name AS studio_name, b.start_time, b.total_cost
FROM Bookings b
JOIN Users u ON b.user_id = u.user_id
JOIN Studios s ON b.studio_id = s.studio_id
WHERE b.start_time BETWEEN CURRENT_DATE - INTERVAL '30 days' AND CURRENT_DATE
  AND b.total_cost >= 3000
  AND s.name IN ('Studio A', 'Studio B');

-- Example SELF JOIN query (view already created in views.sql as v_same_day_studio_bookings)
-- This is just a demonstration query, not creating a duplicate view
SELECT b1.booking_id AS booking1_id, b2.booking_id AS booking2_id, 
       s.name AS studio_name, b1.start_time::date AS booking_date
FROM Bookings b1
JOIN Bookings b2 ON b1.studio_id = b2.studio_id 
                AND b1.booking_id < b2.booking_id
                AND b1.start_time::date = b2.start_time::date
JOIN Studios s ON b1.studio_id = s.studio_id;

-- Grouped: Studios with >1 booking (GROUP BY, HAVING)
SELECT s.name AS studio_name, COUNT(b.booking_id) AS booking_count
FROM Studios s
LEFT JOIN Bookings b ON s.studio_id = b.studio_id
GROUP BY s.name
HAVING COUNT(b.booking_id) > 1;

-- Update with CASE and EXISTS
UPDATE Equipment e
SET is_available = CASE 
    WHEN EXISTS (
        SELECT 1
        FROM Booking_Equipment be
        JOIN Bookings b ON be.booking_id = b.booking_id
        WHERE be.equipment_id = e.equipment_id
        AND b.end_time > CURRENT_TIMESTAMP
    ) THEN FALSE
    ELSE TRUE
END;

-- Nested subquery: users who have never made a payment (NOT EXISTS with correlated subquery)
SELECT u.user_id, u.email
FROM Users u
WHERE EXISTS (
  SELECT 1 FROM Bookings b WHERE b.user_id = u.user_id
)
AND NOT EXISTS (
  SELECT 1
  FROM Payments p
  JOIN Bookings b ON p.booking_id = b.booking_id
  WHERE b.user_id = u.user_id
);

-- Window function: Running total payments per user (PARTITION OVER)
SELECT u.email, p.amount, p.payment_date,
       SUM(p.amount) OVER (PARTITION BY u.user_id ORDER BY p.payment_date) AS running_total
FROM Payments p
JOIN Bookings b ON p.booking_id = b.booking_id
JOIN Users u ON b.user_id = u.user_id;

-- INSERT INTO SELECT: Copy bookings to a temp table
CREATE TEMP TABLE TempBookings AS
SELECT * FROM Bookings WHERE total_cost > 1000;

-- INSERT INTO SELECT: Insert missing payments (example default for unpaid bookings)
INSERT INTO Payments (booking_id, amount, payment_date)
SELECT b.booking_id, 0.00, CURRENT_TIMESTAMP
FROM Bookings b
LEFT JOIN Payments p ON p.booking_id = b.booking_id
WHERE p.booking_id IS NULL;

-- UNION: All actions from logs and payments
SELECT 'Log' AS type, action_time FROM Logs
UNION
SELECT 'Payment' AS type, payment_date FROM Payments;

-- EXPLAIN for analysis
EXPLAIN SELECT * FROM Users;

-- EXPLAIN ANALYZE example on a join with filter
EXPLAIN ANALYZE
SELECT b.booking_id, u.email
FROM Bookings b
JOIN Users u ON u.user_id = b.user_id
WHERE b.total_cost > 2000;