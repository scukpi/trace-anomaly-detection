CREATE TABLE IF NOT EXISTS users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'USER',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trace_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    trace_id VARCHAR(64) NOT NULL,
    raw_json TEXT NOT NULL,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id BIGINT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS detection_result (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    trace_record_id BIGINT NOT NULL,
    result VARCHAR(20) NOT NULL,
    trace_score DOUBLE NOT NULL,
    root_cause VARCHAR(100),
    root_cause_score DOUBLE,
    node_scores_json TEXT,
    propagation_path_json TEXT,
    graph_json TEXT,
    model_version VARCHAR(50) DEFAULT 'gat-v1',
    detect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trace_record_id) REFERENCES trace_record(id)
);

CREATE TABLE IF NOT EXISTS operation_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    username VARCHAR(50),
    action VARCHAR(50),
    detail VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
