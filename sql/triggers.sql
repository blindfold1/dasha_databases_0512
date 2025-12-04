-- Триггер для логирования действий с полисами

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

CREATE TRIGGER trig_policy_log
AFTER INSERT OR UPDATE ON policy
FOR EACH ROW EXECUTE PROCEDURE log_policy_change();
