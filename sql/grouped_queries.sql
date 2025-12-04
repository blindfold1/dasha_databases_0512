-- Grouped: Studios with >1 booking (GROUP BY, HAVING)
SELECT s.name AS studio_name, COUNT(b.booking_id) AS booking_count
FROM Studios s
LEFT JOIN Bookings b ON s.studio_id = b.studio_id
GROUP BY s.name
HAVING COUNT(b.booking_id) > 1;

-- UNION: All actions from logs and payments
SELECT 'Log' AS type, action_time FROM Logs
UNION
SELECT 'Payment' AS type, payment_date FROM Payments
ORDER BY action_time;

-- Group by genre, count tracks
SELECT g.name AS genre, COUNT(t.track_id) AS track_count
FROM Tracks t
JOIN Genres g ON t.genre_id = g.genre_id
GROUP BY g.name;

-- Average cost per studio
SELECT s.name, AVG(b.total_cost) AS avg_cost
FROM Bookings b
JOIN Studios s ON b.studio_id = s.studio_id
GROUP BY s.name;

-- Window functions: rank studios by average booking cost
SELECT s.name,
       AVG(b.total_cost) AS avg_cost,
       RANK() OVER () AS cost_rank
FROM Studios s
LEFT JOIN Bookings b ON b.studio_id = s.studio_id
GROUP BY s.studio_id, s.name
ORDER BY AVG(b.total_cost) DESC;

-- Window with PARTITION: order payments within each user by date and compute lag
SELECT u.user_id, u.email, p.payment_date, p.amount,
       LAG(p.amount) OVER (PARTITION BY u.user_id ORDER BY p.payment_date) AS previous_amount,
       ROW_NUMBER() OVER (PARTITION BY u.user_id ORDER BY p.payment_date) AS payment_seq
FROM Users u
JOIN Bookings b ON b.user_id = u.user_id
JOIN Payments p ON p.booking_id = b.booking_id;

-- GROUPING with HAVING and multiple aggregates
SELECT u.role_id, COUNT(*) AS user_count,
       SUM(CASE WHEN u.email LIKE '%@studio.com' THEN 1 ELSE 0 END) AS corporate_emails
FROM Users u
GROUP BY u.role_id
HAVING COUNT(*) >= 1;