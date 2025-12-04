-- Создание таблиц для Страхового агентства
DROP TABLE IF EXISTS user_log, payment, claim, policy, insurance_product, admin_details, agent_details, client_details, person, role CASCADE;

CREATE TABLE role (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE person (
    id SERIAL PRIMARY KEY,
    role_id INTEGER NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    birth_date DATE,
    passport_number VARCHAR(50),
    FOREIGN KEY (role_id) REFERENCES role(id) ON DELETE RESTRICT
);

CREATE TABLE client_details (
    person_id INTEGER PRIMARY KEY,
    registration_date DATE NOT NULL DEFAULT CURRENT_DATE,
    address TEXT,
    is_vip INTEGER DEFAULT 0,
    FOREIGN KEY (person_id) REFERENCES person(id) ON DELETE CASCADE
);

CREATE TABLE agent_details (
    person_id INTEGER PRIMARY KEY,
    hire_date DATE NOT NULL,
    position VARCHAR(100),
    office VARCHAR(100),
    commission_rate DECIMAL(5,2),
    FOREIGN KEY (person_id) REFERENCES person(id) ON DELETE CASCADE
);

CREATE TABLE admin_details (
    person_id INTEGER PRIMARY KEY,
    position VARCHAR(100),
    permissions TEXT,
    FOREIGN KEY (person_id) REFERENCES person(id) ON DELETE CASCADE
);

CREATE TABLE insurance_product (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    base_price DECIMAL(10,2),
    coverage_description TEXT,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE policy (
    id SERIAL PRIMARY KEY,
    policy_number VARCHAR(50) NOT NULL UNIQUE,
    client_id INTEGER NOT NULL,
    agent_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    premium_amount DECIMAL(10,2),
    status VARCHAR(50),
    FOREIGN KEY (client_id) REFERENCES client_details(person_id) ON DELETE RESTRICT,
    FOREIGN KEY (agent_id) REFERENCES agent_details(person_id) ON DELETE RESTRICT,
    FOREIGN KEY (product_id) REFERENCES insurance_product(id) ON DELETE RESTRICT
);

CREATE TABLE claim (
    id SERIAL PRIMARY KEY,
    policy_id INTEGER NOT NULL,
    claim_date DATE NOT NULL DEFAULT CURRENT_DATE,
    incident_date DATE NOT NULL,
    description TEXT,
    claimed_amount DECIMAL(10,2),
    approved_amount DECIMAL(10,2),
    status VARCHAR(50),
    FOREIGN KEY (policy_id) REFERENCES policy(id) ON DELETE CASCADE
);

CREATE TABLE payment (
    id SERIAL PRIMARY KEY,
    policy_id INTEGER NOT NULL,
    claim_id INTEGER,
    payment_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10,2),
    payment_type VARCHAR(50),
    payment_method VARCHAR(50),
    FOREIGN KEY (policy_id) REFERENCES policy(id) ON DELETE RESTRICT,
    FOREIGN KEY (claim_id) REFERENCES claim(id) ON DELETE SET NULL
);

CREATE TABLE user_log (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    action_description TEXT,
    action_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(50),
    severity VARCHAR(20),
    FOREIGN KEY (person_id) REFERENCES person(id) ON DELETE SET NULL
);

-- Индексы
CREATE INDEX idx_person_role ON person(role_id);
CREATE INDEX idx_policy_client ON policy(client_id);
CREATE INDEX idx_policy_agent ON policy(agent_id);
CREATE INDEX idx_claim_policy ON claim(policy_id);
CREATE INDEX idx_payment_policy ON payment(policy_id);

