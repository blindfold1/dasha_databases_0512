-- ============================================================
-- Лабораторная работа №6
-- Запросы по журналированию событий (логирование)
-- ============================================================

-- 1. INSERT - Создание записей в журнале для различных типов действий

-- 1.1. LOGIN - Вход пользователя в систему
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (1, 'LOGIN', 'Вход в систему', '192.168.0.10', 'INFO');

-- 1.2. REGISTER - Регистрация нового пользователя
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (2, 'REGISTER', 'Регистрация нового пользователя', '192.168.0.11', 'INFO');

-- 1.3. POLICY_CREATED - Создание нового страхового полиса
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (2, 'POLICY_CREATED', 'Создан полис POL-001', '192.168.0.11', 'INFO');

-- 1.4. POLICY_UPDATED - Обновление данных полиса
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (2, 'POLICY_UPDATED', 'Обновлен полис ID 1', '192.168.0.11', 'WARNING');

-- 1.5. CLAIM_CREATED - Подача заявления о страховом случае
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (1, 'CLAIM_CREATED', 'Создан страховой случай для полиса 1', '192.168.0.12', 'WARNING');

-- 1.6. CLAIM_UPDATED - Обработка страхового случая
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (2, 'CLAIM_UPDATED', 'Обработан страховой случай ID 1, одобрена сумма 500.00', '192.168.0.11', 'WARNING');

-- 1.7. USER_CREATED - Создание пользователя администратором
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (3, 'USER_CREATED', 'Создан пользователь user@example.com', '192.168.0.10', 'INFO');

-- 1.8. USER_UPDATED - Обновление данных пользователя
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (3, 'USER_UPDATED', 'Обновлен пользователь ID 1', '192.168.0.10', 'INFO');

-- 1.9. USER_DELETED - Удаление пользователя
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (3, 'USER_DELETED', 'Удален пользователь ID 1', '192.168.0.10', 'WARNING');

-- 1.10. LOGIN_FAILED - Неудачная попытка входа (безопасность)
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (NULL, 'LOGIN_FAILED', 'Неудачная попытка входа с email user@example.com', '192.168.0.99', 'SECURITY');

-- 1.11. PRODUCT_CREATED - Создание страхового продукта
INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) 
VALUES (3, 'PRODUCT_CREATED', 'Создан страховой продукт "Страхование авто"', '192.168.0.10', 'INFO');

-- 2. SELECT - Выборка и анализ записей журнала

-- 2.1. Выборка последних действий конкретного пользователя
SELECT action_time, action_type, action_description, severity
FROM user_log 
WHERE person_id = 1 
ORDER BY action_time DESC 
LIMIT 10;

-- 2.2. Выборка действий по типу
SELECT action_time, action_description, ip_address, severity
FROM user_log
WHERE action_type = 'POLICY_CREATED'
ORDER BY action_time DESC;

-- 2.3. Выборка действий по уровню важности
SELECT action_time, action_type, action_description, person_id
FROM user_log
WHERE severity = 'WARNING'
ORDER BY action_time DESC;

-- 2.4. Выборка событий безопасности
SELECT action_time, action_type, action_description, ip_address
FROM user_log
WHERE severity = 'SECURITY'
ORDER BY action_time DESC;

-- 2.5. Выборка действий за последние 7 дней
SELECT action_time, action_type, action_description, severity
FROM user_log
WHERE action_time >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY action_time DESC;

-- 2.6. Выборка действий конкретного пользователя за период
SELECT action_time, action_type, action_description, severity
FROM user_log
WHERE person_id = 1 
  AND action_time >= '2024-01-01'
  AND action_time < '2024-02-01'
ORDER BY action_time DESC;

-- 3. Аналитические запросы с GROUP BY

-- 3.1. Статистика действий по типу
SELECT action_type, COUNT(*) as count 
FROM user_log 
GROUP BY action_type
ORDER BY count DESC;

-- 3.2. Статистика действий по уровню важности
SELECT severity, COUNT(*) as count
FROM user_log
GROUP BY severity
ORDER BY count DESC;

-- 3.3. Статистика действий по пользователям
SELECT person_id, COUNT(*) as action_count
FROM user_log
WHERE person_id IS NOT NULL
GROUP BY person_id
ORDER BY action_count DESC
LIMIT 10;

-- 3.4. Статистика действий по дням
SELECT DATE(action_time) as action_date, COUNT(*) as count
FROM user_log
GROUP BY DATE(action_time)
ORDER BY action_date DESC
LIMIT 30;

-- 3.5. Статистика по типам действий и уровням важности
SELECT action_type, severity, COUNT(*) as count
FROM user_log
GROUP BY action_type, severity
ORDER BY action_type, severity;

-- 4. JOIN запросы для получения дополнительной информации

-- 4.1. Журнал с именами пользователей
SELECT ul.action_time, ul.action_type, ul.action_description, 
       p.first_name || ' ' || p.last_name as user_name, ul.severity
FROM user_log ul
LEFT JOIN person p ON ul.person_id = p.id
ORDER BY ul.action_time DESC
LIMIT 20;

-- 4.2. Статистика действий по ролям пользователей
SELECT r.name as role_name, COUNT(*) as action_count
FROM user_log ul
JOIN person p ON ul.person_id = p.id
JOIN role r ON p.role_id = r.id
WHERE ul.person_id IS NOT NULL
GROUP BY r.name
ORDER BY action_count DESC;

-- 4.3. Последние действия агентов
SELECT ul.action_time, ul.action_type, ul.action_description,
       p.first_name || ' ' || p.last_name as agent_name
FROM user_log ul
JOIN person p ON ul.person_id = p.id
JOIN role r ON p.role_id = r.id
WHERE r.name = 'agent'
ORDER BY ul.action_time DESC
LIMIT 20;

-- 5. Запросы с HAVING для фильтрации групп

-- 5.1. Пользователи с большим количеством действий
SELECT person_id, COUNT(*) as action_count
FROM user_log
WHERE person_id IS NOT NULL
GROUP BY person_id
HAVING COUNT(*) > 10
ORDER BY action_count DESC;

-- 5.2. Типы действий, которые встречаются чаще 5 раз
SELECT action_type, COUNT(*) as count
FROM user_log
GROUP BY action_type
HAVING COUNT(*) > 5
ORDER BY count DESC;

-- 6. Триггер для автоматического логирования (пример, закомментирован)
-- 
/*
CREATE OR REPLACE FUNCTION log_policy_change() RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO user_log (person_id, action_type, action_description, severity) 
        VALUES (NEW.agent_id, 'POLICY_CREATED', 'Создан полис ' || NEW.policy_number, 'INFO');
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO user_log (person_id, action_type, action_description, severity) 
        VALUES (NEW.agent_id, 'POLICY_UPDATED', 'Обновлен полис ' || NEW.policy_number, 'INFO');
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER policy_log_trigger
AFTER INSERT OR UPDATE ON policy
FOR EACH ROW
EXECUTE FUNCTION log_policy_change();
*/


