-- Вставка начальных данных для Страхового агентства

-- Роли
INSERT INTO role (name) VALUES 
('admin'),
('agent'),
('client');

-- Пользователи (Person)
-- Пароли (в реальном приложении должны быть хеши)
-- adminpass, agentpass, qwerty123
INSERT INTO person (role_id, first_name, last_name, phone, email, password, birth_date, passport_number) VALUES
(3, 'Иван', 'Петров', '+375291234567', 'ivan.petrov@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWrn3IvnVdy.Im.X.F/LwH.3.i.1e', '1990-05-12', 'MP1234567'),
(2, 'Сергей', 'Ковалев', '+375445558877', 'sergey.kovalev@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWrn3IvnVdy.Im.X.F/LwH.3.i.1e', '1987-08-20', 'MP7654321'),
(1, 'Екатерина', 'Админова', '+375331112233', 'admin@insurance.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWrn3IvnVdy.Im.X.F/LwH.3.i.1e', '1995-04-01', 'MP9876543');

-- Детализация ролей
INSERT INTO client_details (person_id, registration_date, address, is_vip) VALUES
(1, '2024-01-15', 'г. Минск, ул. Ленина 10', 1);

INSERT INTO agent_details (person_id, hire_date, position, office, commission_rate) VALUES
(2, '2023-11-01', 'Страховой агент', 'Минск-Юг', 5.00);

INSERT INTO admin_details (person_id, position, permissions) VALUES
(3, 'Главный администратор', 'ALL');

-- Страховые продукты
INSERT INTO insurance_product (name, description, base_price, coverage_description, is_active) VALUES
('Страхование авто', 'КАСКО и ОСАГО', 250.00, 'ДТП, угон', 1),
('Медицинская страховка', 'Покрытие лечения и госпитализации', 180.00, 'Травмы, операции', 1);

-- Полисы
INSERT INTO policy (policy_number, client_id, agent_id, product_id, start_date, end_date, premium_amount, status) VALUES
('POL-001', 1, 2, 1, '2024-01-20', '2025-01-20', 250.00, 'active');

-- Страховые случаи (Claims)
INSERT INTO claim (policy_id, claim_date, incident_date, description, claimed_amount, approved_amount, status) VALUES
(1, '2024-02-14', '2024-02-10', 'ДТП на парковке', 800.00, 500.00, 'approved');

-- Платежи
INSERT INTO payment (policy_id, claim_id, payment_date, amount, payment_type, payment_method) VALUES
(1, 1, '2024-02-15', 500.00, 'claim_payout', 'bank_transfer');

-- Логи
INSERT INTO user_log (person_id, action_type, action_description, action_time, ip_address, severity) VALUES
(3, 'LOGIN', 'Администратор вошел в систему', CURRENT_TIMESTAMP, '192.168.0.10', 'info'),
(2, 'CREATE_POLICY', 'Агент оформил новый полис', CURRENT_TIMESTAMP, '192.168.0.11', 'info'),
(1, 'CLAIM_CREATED', 'Клиент подал заявку', CURRENT_TIMESTAMP, '192.168.0.12', 'warning');

