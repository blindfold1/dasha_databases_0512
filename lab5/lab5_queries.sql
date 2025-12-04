
-- Получить список всех страховых агентов (role_id = 2)
SELECT * FROM person WHERE role_id = 2;

-- Получить только Имя, Фамилию и Email всех пользователей
SELECT first_name, last_name, email FROM person;

--  Выборка с использованием логических операторов (AND) и сортировкой (ORDER BY)
-- Найти активные полисы с премией больше 1000, отсортированные по сумме
SELECT * FROM policy 
WHERE status = 'active' AND premium_amount > 1000
ORDER BY premium_amount DESC;

--  Выборка с поиском по шаблону (LIKE)
-- Найти клиентов, живущих в Минске
SELECT * FROM client_details 
WHERE address LIKE '%Минск%';

--  Выборка с проверкой на диапазон (BETWEEN)
-- Найти полисы, оформленные в январе 2024 года
SELECT * FROM policy 
WHERE start_date BETWEEN '2024-01-01' AND '2024-01-31';

-- Использование агрегатной функции (COUNT)
-- Посчитать общее количество страховых случаев
SELECT COUNT(*) AS total_claims FROM claim;

--  Использование агрегатной функции (MAX, MIN)
-- Найти самую дорогую и самую дешевую страховку (базовая цена)
SELECT MAX(base_price) as max_price, MIN(base_price) as min_price 
FROM insurance_product;

--  Группировка данных (GROUP BY) по одной таблице
-- Посчитать количество пользователей каждой роли
SELECT role_id, COUNT(*) as user_count 
FROM person 
GROUP BY role_id;

--  Группировка с фильтрацией групп (HAVING)
-- Найти продукты, которые продавались более 5 раз (используя таблицу полисов)
SELECT product_id, COUNT(*) as sales_count
FROM policy
GROUP BY product_id
HAVING COUNT(*) > 5;

--  Простой JOIN двух таблиц
-- Получить список пользователей с названием их роли
SELECT p.first_name, p.last_name, r.name as role_name
FROM person p
JOIN role r ON p.role_id = r.id;

--  Простой LEFT JOIN
-- Получить список всех страховых случаев и связанных с ними платежей (если есть)
SELECT c.description, c.claimed_amount, pay.amount as payment_amount
FROM claim c
LEFT JOIN payment pay ON c.id = pay.claim_id;

-- Вложенный запрос (Subquery)
-- Клиенты, у которых есть одобренные выплаты
SELECT email, first_name, last_name 
FROM person 
WHERE id IN (
    SELECT client_id FROM policy 
    WHERE id IN (SELECT policy_id FROM claim WHERE status = 'approved')
);
