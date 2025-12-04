-- SELECT
SELECT u.email, r.role_name FROM Users u JOIN Roles r ON u.role_id = r.role_id;

-- INSERT
INSERT INTO Users (email, password_hash, first_name, last_name, role_id)
VALUES ('test@studio.com', 'hash123', 'Тест', 'Пользователь', 3);

-- UPDATE
UPDATE Users SET first_name = 'Обновленный' WHERE email = 'test@studio.com';

-- DELETE
DELETE FROM Users WHERE email = 'test@studio.com';

-- SELECT Studios
SELECT * FROM Studios;

-- SELECT Equipment
SELECT * FROM Equipment WHERE is_available = TRUE;

-- SELECT Bookings with user and studio
SELECT b.booking_id, u.email, s.name, b.start_time, b.end_time
FROM Bookings b
JOIN Users u ON b.user_id = u.user_id
JOIN Studios s ON b.studio_id = s.studio_id;

-- SELECT Tracks with genre
SELECT t.title, g.name as genre, u.email
FROM Tracks t
JOIN Genres g ON t.genre_id = g.genre_id
JOIN Users u ON t.user_id = u.user_id;