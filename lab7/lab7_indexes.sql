-- Обоснование индексов:
-- Индексы создаются для ускорения поиска по полям, которые часто используются в условиях WHERE и JOIN.
-- В нашем проекте (Страховое Агентство) основная нагрузка идет на поиск полисов по клиентам, агентам и продуктам.

-- 1. Индекс для поиска людей по роли (частая операция при фильтрации пользователей - админов, агентов)
CREATE INDEX IF NOT EXISTS idx_person_role ON person(role_id);

-- 2. Индекс для быстрого поиска полисов клиента (Личный кабинет клиента)
CREATE INDEX IF NOT EXISTS idx_policy_client ON policy(client_id);

-- 3. Индекс для отчетов агента (поиск полисов, проданных агентом)
CREATE INDEX IF NOT EXISTS idx_policy_agent ON policy(agent_id);

-- 4. Индекс для поиска страховых случаев по полису (при просмотре истории полиса)
CREATE INDEX IF NOT EXISTS idx_claim_policy ON claim(policy_id);

-- 5. Индекс для поиска платежей по полису (финансовые отчеты)
CREATE INDEX IF NOT EXISTS idx_payment_policy ON payment(policy_id);



