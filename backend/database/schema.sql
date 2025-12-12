-- Broker Copilot Database Schema for Antigravity Integration
-- Generated from Techfest sample data structure

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Clients Table
CREATE TABLE IF NOT EXISTS clients (
    client_id VARCHAR(50) PRIMARY KEY,
    client_name VARCHAR(255) NOT NULL,
    client_segment VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_client_segment CHECK (client_segment IN (
        'CLIENT_SEGMENT_MIDDLE_MKT', 
        'CLIENT_SEGMENT_RISK_MGMT',
        'CLIENT_SEGMENT_GLOBAL',
        'CLIENT_SEGMENT_SPECIALTY'
    ))
);

CREATE INDEX idx_clients_segment ON clients(client_segment);
CREATE INDEX idx_clients_name ON clients(client_name);

-- 2. Brokers Table
CREATE TABLE IF NOT EXISTS brokers (
    broker_id VARCHAR(50) PRIMARY KEY,
    broker_name VARCHAR(255) NOT NULL,
    specialist_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_brokers_name ON brokers(broker_name);
CREATE INDEX idx_brokers_specialist ON brokers(specialist_name);

-- 3. Carriers Table
CREATE TABLE IF NOT EXISTS carriers (
    carrier_id VARCHAR(50) PRIMARY KEY,
    carrier_name VARCHAR(255) NOT NULL,
    integration_status VARCHAR(50) DEFAULT 'Not Applicable',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_integration_status CHECK (integration_status IN (
        'Not Applicable',
        'Integrated',
        'Pending',
        'Manual'
    ))
);

CREATE INDEX idx_carriers_name ON carriers(carrier_name);
CREATE INDEX idx_carriers_integration ON carriers(integration_status);

-- 4. Placements Table
CREATE TABLE IF NOT EXISTS placements (
    placement_id VARCHAR(50) PRIMARY KEY,
    placement_name VARCHAR(255) NOT NULL,
    client_id VARCHAR(50) NOT NULL,
    broker_id VARCHAR(50) NOT NULL,
    created_date TIMESTAMP,
    effective_date DATE,
    expiry_date DATE,
    status VARCHAR(50),
    renewal_status VARCHAR(50),
    renewal_status_code VARCHAR(50),
    production_code VARCHAR(50),
    incumbent_indicator BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(client_id) ON DELETE CASCADE,
    FOREIGN KEY (broker_id) REFERENCES brokers(broker_id) ON DELETE CASCADE,
    CONSTRAINT chk_status CHECK (status IN (
        'Bound', 'Received', 'Submitted', 'Declination', 
        'Not Taken Up', 'Quote', 'No Response', 'Indication'
    )),
    CONSTRAINT chk_renewal_status_code CHECK (renewal_status_code IN (
        'RENEWAL_STATUS_FULLY_RENEWED',
        'RENEWAL_STATUS_IN_PROGRESS',
        'RENEWAL_STATUS_PARTIALLY_RENEWED',
        'RENEWAL_STATUS_OUT_OF_SCOPE',
        'RENEWAL_STATUS_NOT_STARTED'
    ))
);

CREATE INDEX idx_placements_client ON placements(client_id);
CREATE INDEX idx_placements_broker ON placements(broker_id);
CREATE INDEX idx_placements_expiry ON placements(expiry_date);
CREATE INDEX idx_placements_status ON placements(status);
CREATE INDEX idx_placements_renewal_status ON placements(renewal_status_code);
CREATE INDEX idx_placements_production_code ON placements(production_code);

-- 5. Policies Table
CREATE TABLE IF NOT EXISTS policies (
    policy_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    placement_id VARCHAR(50) NOT NULL,
    carrier_id VARCHAR(50) NOT NULL,
    coverage_type VARCHAR(100),
    product_line VARCHAR(100),
    policy_limit DECIMAL(15, 2),
    coverage_premium DECIMAL(15, 2),
    tria_premium DECIMAL(15, 2),
    total_premium DECIMAL(15, 2),
    commission_percentage DECIMAL(5, 2),
    commission_amount DECIMAL(15, 2),
    participation_status VARCHAR(100),
    participation_percentage INTEGER,
    integration_status VARCHAR(100),
    is_incumbent BOOLEAN DEFAULT FALSE,
    is_renewal BOOLEAN DEFAULT FALSE,
    non_admitted_market BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (placement_id) REFERENCES placements(placement_id) ON DELETE CASCADE,
    FOREIGN KEY (carrier_id) REFERENCES carriers(carrier_id) ON DELETE CASCADE,
    CONSTRAINT chk_participation_status CHECK (participation_status IN (
        'QUOTATION_STATUS_QUOTED',
        'QUOTATION_STATUS_BOUND',
        'QUOTATION_STATUS_DECLINED',
        'QUOTATION_STATUS_PENDING',
        'QUOTATION_STATUS_NO_RESPONSE'
    )),
    CONSTRAINT chk_participation_percentage CHECK (participation_percentage >= 0 AND participation_percentage <= 100)
);

CREATE INDEX idx_policies_placement ON policies(placement_id);
CREATE INDEX idx_policies_carrier ON policies(carrier_id);
CREATE INDEX idx_policies_coverage ON policies(coverage_type);
CREATE INDEX idx_policies_product_line ON policies(product_line);
CREATE INDEX idx_policies_total_premium ON policies(total_premium DESC);
CREATE INDEX idx_policies_participation_status ON policies(participation_status);

-- 6. Submissions Table
CREATE TABLE IF NOT EXISTS submissions (
    submission_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    placement_id VARCHAR(50) NOT NULL,
    carrier_id VARCHAR(50) NOT NULL,
    sent_date DATE,
    response_date DATE,
    declination_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (placement_id) REFERENCES placements(placement_id) ON DELETE CASCADE,
    FOREIGN KEY (carrier_id) REFERENCES carriers(carrier_id) ON DELETE CASCADE
);

CREATE INDEX idx_submissions_placement ON submissions(placement_id);
CREATE INDEX idx_submissions_carrier ON submissions(carrier_id);
CREATE INDEX idx_submissions_sent_date ON submissions(sent_date);
CREATE INDEX idx_submissions_response_date ON submissions(response_date);

-- 7. Renewal Pipeline Materialized View (for Performance)
CREATE MATERIALIZED VIEW IF NOT EXISTS renewal_pipeline AS
SELECT 
    p.placement_id,
    p.placement_name,
    c.client_name,
    c.client_segment,
    p.expiry_date,
    p.effective_date,
    p.renewal_status,
    p.renewal_status_code,
    p.status AS placement_status,
    pol.total_premium AS premium_at_risk,
    pol.coverage_type,
    pol.product_line,
    EXTRACT(DAY FROM (p.expiry_date - CURRENT_DATE))::INTEGER AS days_to_expiry,
    b.broker_name,
    b.specialist_name,
    car.carrier_name,
    pol.participation_percentage,
    pol.participation_status,
    pol.is_incumbent,
    -- Priority Score Calculation (0-100 scale)
    (
        -- Premium Factor (30 points max)
        CASE 
            WHEN pol.total_premium > 1000000 THEN 30
            WHEN pol.total_premium > 500000 THEN 20
            WHEN pol.total_premium > 100000 THEN 10
            ELSE 5
        END +
        -- Time to Expiry (40 points max)
        CASE 
            WHEN EXTRACT(DAY FROM (p.expiry_date - CURRENT_DATE)) <= 30 THEN 40
            WHEN EXTRACT(DAY FROM (p.expiry_date - CURRENT_DATE)) <= 90 THEN 30
            WHEN EXTRACT(DAY FROM (p.expiry_date - CURRENT_DATE)) <= 180 THEN 20
            ELSE 10
        END +
        -- Incumbent Status (15 points max)
        CASE 
            WHEN pol.is_incumbent THEN 15
            ELSE 5
        END +
        -- Carrier Response Status (10 points max)
        CASE 
            WHEN pol.participation_status = 'QUOTATION_STATUS_BOUND' THEN 15
            WHEN pol.participation_status = 'QUOTATION_STATUS_QUOTED' THEN 10
            WHEN pol.participation_status = 'QUOTATION_STATUS_PENDING' THEN 5
            ELSE 3
        END +
        -- Renewal Progress (5 points max)
        CASE 
            WHEN p.renewal_status_code = 'RENEWAL_STATUS_FULLY_RENEWED' THEN 5
            WHEN p.renewal_status_code = 'RENEWAL_STATUS_PARTIALLY_RENEWED' THEN 3
            WHEN p.renewal_status_code = 'RENEWAL_STATUS_IN_PROGRESS' THEN 4
            ELSE 1
        END
    )::INTEGER AS priority_score
FROM placements p
LEFT JOIN clients c ON p.client_id = c.client_id
LEFT JOIN policies pol ON p.placement_id = pol.placement_id
LEFT JOIN brokers b ON p.broker_id = b.broker_id
LEFT JOIN carriers car ON pol.carrier_id = car.carrier_id
WHERE p.expiry_date >= CURRENT_DATE;

CREATE UNIQUE INDEX idx_renewal_pipeline_placement ON renewal_pipeline(placement_id);
CREATE INDEX idx_renewal_pipeline_expiry ON renewal_pipeline(expiry_date);
CREATE INDEX idx_renewal_pipeline_priority ON renewal_pipeline(priority_score DESC);
CREATE INDEX idx_renewal_pipeline_broker ON renewal_pipeline(broker_name);
CREATE INDEX idx_renewal_pipeline_client ON renewal_pipeline(client_name);
CREATE INDEX idx_renewal_pipeline_days_to_expiry ON renewal_pipeline(days_to_expiry);

-- 8. Analytics Summary View
CREATE OR REPLACE VIEW analytics_summary AS
SELECT 
    COUNT(DISTINCT placement_id) AS total_placements,
    COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_FULLY_RENEWED' THEN placement_id END) AS fully_renewed,
    COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_IN_PROGRESS' THEN placement_id END) AS in_progress,
    COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_PARTIALLY_RENEWED' THEN placement_id END) AS partially_renewed,
    COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_OUT_OF_SCOPE' THEN placement_id END) AS out_of_scope,
    SUM(premium_at_risk) AS total_premium_at_risk,
    AVG(premium_at_risk) AS avg_premium_at_risk,
    AVG(priority_score) AS avg_priority_score,
    MAX(priority_score) AS max_priority_score,
    COUNT(DISTINCT CASE WHEN days_to_expiry <= 30 THEN placement_id END) AS expiring_30_days,
    COUNT(DISTINCT CASE WHEN days_to_expiry <= 90 THEN placement_id END) AS expiring_90_days,
    COUNT(DISTINCT CASE WHEN days_to_expiry <= 180 THEN placement_id END) AS expiring_180_days,
    COUNT(DISTINCT broker_name) AS total_brokers,
    COUNT(DISTINCT carrier_name) AS total_carriers,
    COUNT(DISTINCT client_name) AS total_clients
FROM renewal_pipeline;

-- 9. Broker Performance View
CREATE OR REPLACE VIEW broker_performance AS
SELECT 
    broker_name,
    specialist_name,
    COUNT(DISTINCT placement_id) AS total_placements,
    SUM(premium_at_risk) AS total_premium_managed,
    AVG(priority_score) AS avg_priority_score,
    COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_FULLY_RENEWED' THEN placement_id END) AS fully_renewed_count,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN renewal_status_code = 'RENEWAL_STATUS_FULLY_RENEWED' THEN placement_id END) / 
        NULLIF(COUNT(DISTINCT placement_id), 0), 
        2
    ) AS renewal_rate_percentage
FROM renewal_pipeline
GROUP BY broker_name, specialist_name
ORDER BY total_premium_managed DESC;

-- 10. Carrier Performance View
CREATE OR REPLACE VIEW carrier_performance AS
SELECT 
    car.carrier_name,
    car.integration_status,
    COUNT(DISTINCT pol.placement_id) AS total_placements,
    SUM(pol.total_premium) AS total_premium,
    AVG(pol.participation_percentage) AS avg_participation_pct,
    COUNT(DISTINCT CASE WHEN pol.participation_status = 'QUOTATION_STATUS_QUOTED' THEN pol.placement_id END) AS quoted_count,
    COUNT(DISTINCT CASE WHEN pol.participation_status = 'QUOTATION_STATUS_BOUND' THEN pol.placement_id END) AS bound_count,
    COUNT(DISTINCT CASE WHEN pol.participation_status = 'QUOTATION_STATUS_DECLINED' THEN pol.placement_id END) AS declined_count,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN pol.participation_status = 'QUOTATION_STATUS_BOUND' THEN pol.placement_id END) / 
        NULLIF(COUNT(DISTINCT pol.placement_id), 0),
        2
    ) AS bind_rate_percentage
FROM carriers car
LEFT JOIN policies pol ON car.carrier_id = pol.carrier_id
GROUP BY car.carrier_name, car.integration_status
ORDER BY total_premium DESC;

-- Functions and Triggers

-- Function to refresh materialized view
CREATE OR REPLACE FUNCTION refresh_renewal_pipeline()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY renewal_pipeline;
END;
$$ LANGUAGE plpgsql;

-- Trigger function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply triggers to all tables
CREATE TRIGGER update_clients_updated_at BEFORE UPDATE ON clients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_brokers_updated_at BEFORE UPDATE ON brokers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_carriers_updated_at BEFORE UPDATE ON carriers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_placements_updated_at BEFORE UPDATE ON placements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_policies_updated_at BEFORE UPDATE ON policies
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_submissions_updated_at BEFORE UPDATE ON submissions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Initial materialized view refresh
SELECT refresh_renewal_pipeline();

-- Grant permissions (uncomment and adjust for production)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO broker_copilot_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO broker_copilot_user;
-- GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO broker_copilot_user;
