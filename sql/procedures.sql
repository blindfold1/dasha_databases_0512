-- Процедура для обновления статуса полиса
CREATE OR REPLACE PROCEDURE update_policy_status(
    p_policy_id INT, 
    p_new_status VARCHAR
)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE policy SET status = p_new_status WHERE id = p_policy_id;
END;
$$;
