-- Представление для полисов с деталями
CREATE OR REPLACE VIEW v_policy_details AS
SELECT 
    p.id,
    p.policy_number,
    p.start_date,
    p.end_date,
    p.premium_amount,
    p.status,
    prod.name as product_name,
    c.first_name || ' ' || c.last_name as client_name,
    a.first_name || ' ' || a.last_name as agent_name
FROM policy p
JOIN insurance_product prod ON p.product_id = prod.id
JOIN person c ON p.client_id = c.id
JOIN person a ON p.agent_id = a.id;
