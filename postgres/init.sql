-- ============================================================
-- PLATAFORMA INVERSA DE OBSERVABILIDAD Y MITIGACIÓN DE FRAUDE
-- Modelo de datos completo para E-Commerce
-- ============================================================

-- ============================================================
-- 1. TABLA DE CLIENTES (E-Commerce)
-- ============================================================
CREATE TABLE IF NOT EXISTS customers (
    customer_id       VARCHAR(50) PRIMARY KEY,
    email             VARCHAR(255) UNIQUE NOT NULL,
    first_name        VARCHAR(100),
    last_name         VARCHAR(100),
    country           VARCHAR(100),
    city              VARCHAR(100),
    account_age_days  INTEGER,
    total_purchases   INTEGER DEFAULT 0,
    avg_order_value   NUMERIC(12,2) DEFAULT 0,
    risk_tier         VARCHAR(20) DEFAULT 'LOW', -- LOW, MEDIUM, HIGH
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_risk ON customers(risk_tier);

-- ============================================================
-- 2. TABLA DE PRODUCTOS
-- ============================================================
CREATE TABLE IF NOT EXISTS products (
    product_id        VARCHAR(50) PRIMARY KEY,
    sku               VARCHAR(100) UNIQUE NOT NULL,
    name              VARCHAR(255),
    category          VARCHAR(100),
    price             NUMERIC(10,2),
    stock_quantity    INTEGER DEFAULT 0,
    is_high_value     BOOLEAN DEFAULT FALSE, -- Para detectar scalping
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_category ON products(category);

-- ============================================================
-- 3. TABLA DE TRANSACCIONES (Eventos en tiempo real)
-- ============================================================
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id    VARCHAR(100) PRIMARY KEY,
    trace_id          VARCHAR(100) NOT NULL, -- CLAVE: para reverse tracing
    customer_id       VARCHAR(50) REFERENCES customers(customer_id),
    product_id        VARCHAR(50) REFERENCES products(product_id),
    amount            NUMERIC(12,2) NOT NULL,
    currency          VARCHAR(3) DEFAULT 'USD',
    channel           VARCHAR(20), -- WEB, MOBILE, POS
    ip_address        VARCHAR(45),
    device_fingerprint VARCHAR(255),
    geo_country       VARCHAR(100),
    geo_city          VARCHAR(100),
    event_timestamp   TIMESTAMP NOT NULL,
    status            VARCHAR(20) DEFAULT 'PENDING', -- PENDING, APPROVED, CHALLENGED, BLOCKED
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_transactions_trace ON transactions(trace_id);
CREATE INDEX idx_transactions_customer ON transactions(customer_id);
CREATE INDEX idx_transactions_timestamp ON transactions(event_timestamp);
CREATE INDEX idx_transactions_status ON transactions(status);

-- ============================================================
-- 4. TABLA DE DECISIONES DEL MOTOR DE RIESGO
-- ============================================================
CREATE TABLE IF NOT EXISTS risk_decisions (
    decision_id       VARCHAR(100) PRIMARY KEY,
    trace_id          VARCHAR(100) NOT NULL,
    transaction_id    VARCHAR(100) REFERENCES transactions(transaction_id),
    customer_id       VARCHAR(50),
    decision          VARCHAR(20) NOT NULL, -- APPROVE, REVIEW, CHALLENGE, BLOCK
    risk_score        NUMERIC(5,4), -- 0.0000 a 1.0000
    rules_triggered   TEXT, -- JSON array de reglas disparadas
    features_used     TEXT, -- JSON de features calculadas
    processing_time_ms INTEGER,
    evaluated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_risk_trace ON risk_decisions(trace_id);
CREATE INDEX idx_risk_transaction ON risk_decisions(transaction_id);
CREATE INDEX idx_risk_decision ON risk_decisions(decision);

-- ============================================================
-- 5. TABLA DE ACCIONES DE MITIGACIÓN
-- ============================================================
CREATE TABLE IF NOT EXISTS mitigation_actions (
    action_id         VARCHAR(100) PRIMARY KEY,
    trace_id          VARCHAR(100) NOT NULL,
    transaction_id    VARCHAR(100) REFERENCES transactions(transaction_id),
    customer_id       VARCHAR(50),
    action_type       VARCHAR(50) NOT NULL, -- BLOCK_CARD, REQUIRE_MFA, FREEZE_ACCOUNT, CANCEL_ORDER
    action_status     VARCHAR(20) DEFAULT 'PENDING', -- PENDING, EXECUTED, FAILED
    gateway_response  TEXT, -- Respuesta del gateway mock
    executed_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    execution_time_ms INTEGER
);

CREATE INDEX idx_mitigation_trace ON mitigation_actions(trace_id);
CREATE INDEX idx_mitigation_action ON mitigation_actions(action_type);

-- ============================================================
-- 6. TABLA DE SPANS DE TRACING (Observabilidad Inversa)
-- ============================================================
CREATE TABLE IF NOT EXISTS trace_spans (
    span_id           VARCHAR(100) PRIMARY KEY,
    trace_id          VARCHAR(100) NOT NULL,
    parent_span_id    VARCHAR(100),
    service_name      VARCHAR(100) NOT NULL, -- producer, kafka, flink, risk_engine, mitigation
    operation_name    VARCHAR(200),
    start_time        TIMESTAMP NOT NULL,
    duration_ms       INTEGER,
    status            VARCHAR(20), -- OK, ERROR
    attributes        TEXT, -- JSON de atributos del span
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_trace_spans_trace ON trace_spans(trace_id);
CREATE INDEX idx_trace_spans_service ON trace_spans(service_name);

-- ============================================================
-- 7. TABLA DE PATRONES DE FRAUDE DETECTADOS
-- ============================================================
CREATE TABLE IF NOT EXISTS fraud_patterns (
    pattern_id        VARCHAR(100) PRIMARY KEY,
    trace_id          VARCHAR(100) NOT NULL,
    pattern_type      VARCHAR(50) NOT NULL, -- CARD_TESTING, ATO, FRIENDLY_FRAUD, REFUND_ABUSE, BOT_SCALPING
    confidence        NUMERIC(5,4),
    affected_customers TEXT, -- JSON array
    affected_transactions TEXT, -- JSON array
    detected_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_fraud_patterns_type ON fraud_patterns(pattern_type);
CREATE INDEX idx_fraud_patterns_trace ON fraud_patterns(trace_id);

-- ============================================================
-- 8. DATOS SEMILLA (Seed Data)
-- ============================================================

-- Clientes de ejemplo
INSERT INTO customers (customer_id, email, first_name, last_name, country, city, account_age_days, total_purchases, avg_order_value, risk_tier) VALUES
('CUST-001', 'allan.gonzales@example.com', 'Allan', 'Gonzales', 'Peru', 'Lima', 365, 45, 120.50, 'LOW'),
('CUST-002', 'maria.lopez@example.com', 'Maria', 'Lopez', 'Peru', 'Arequipa', 180, 12, 85.30, 'LOW'),
('CUST-003', 'carlos.mendez@example.com', 'Carlos', 'Mendez', 'Peru', 'Trujillo', 90, 8, 250.00, 'MEDIUM'),
('CUST-004', 'rosa.morales@example.com', 'Rosa', 'Morales', 'Colombia', 'Bogota', 30, 2, 450.00, 'HIGH'),
('CUST-005', 'john.doe@example.com', 'John', 'Doe', 'United States', 'New York', 720, 120, 95.75, 'LOW');

-- Productos de ejemplo
INSERT INTO products (product_id, sku, name, category, price, stock_quantity, is_high_value) VALUES
('PROD-001', 'SKU-LAPTOP-001', 'Laptop Gaming Pro', 'Electronics', 1500.00, 50, TRUE),
('PROD-002', 'SKU-PHONE-001', 'Smartphone X', 'Electronics', 800.00, 100, TRUE),
('PROD-003', 'SKU-BOOK-001', 'Data Engineering Book', 'Books', 45.00, 500, FALSE),
('PROD-004', 'SKU-SHOES-001', 'Running Shoes', 'Fashion', 120.00, 200, FALSE),
('PROD-005', 'SKU-WATCH-001', 'Smartwatch Pro', 'Electronics', 350.00, 75, TRUE);

-- ============================================================
-- FIN DEL SCRIPT
-- ============================================================