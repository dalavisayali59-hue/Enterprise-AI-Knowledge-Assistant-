-- Enterprise AI Knowledge Assistant Database Script
-- Compatible with MySQL 8.0+

CREATE DATABASE IF NOT EXISTS enterprise_ai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE enterprise_ai_db;

-- Drop existing tables to allow clean setup
DROP TABLE IF EXISTS activity;
DROP TABLE IF EXISTS logs;
DROP TABLE IF EXISTS fraud_predictions;
DROP TABLE IF EXISTS customer_predictions;
DROP TABLE IF EXISTS chat_history;
DROP TABLE IF EXISTS embeddings;
DROP TABLE IF EXISTS documents;
DROP TABLE IF EXISTS users;

-- 1. Users Table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_email (email),
    INDEX idx_user_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Documents Table
CREATE TABLE documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    filepath VARCHAR(512) NOT NULL,
    file_type VARCHAR(10) NOT NULL,
    file_size INT NOT NULL,
    user_id INT NOT NULL,
    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    chunk_count INT DEFAULT 0,
    status VARCHAR(50) DEFAULT 'processed',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_doc_user (user_id),
    INDEX idx_doc_uploaded (uploaded_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Embeddings Table
CREATE TABLE embeddings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    document_id INT NOT NULL,
    chunk_index INT NOT NULL,
    chunk_text TEXT NOT NULL,
    chroma_id VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
    INDEX idx_emb_doc (document_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Chat History Table
CREATE TABLE chat_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    question TEXT NOT NULL,
    response TEXT NOT NULL,
    retrieved_chunks TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_chat_user (user_id),
    INDEX idx_chat_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Customer Predictions Table
CREATE TABLE customer_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    credit_score INT NOT NULL,
    geography VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    age INT NOT NULL,
    tenure INT NOT NULL,
    balance DOUBLE NOT NULL,
    num_of_products INT NOT NULL,
    has_cr_card INT NOT NULL,
    is_active_member INT NOT NULL,
    estimated_salary DOUBLE NOT NULL,
    churn_prediction INT NOT NULL,
    churn_probability DOUBLE NOT NULL,
    model_used VARCHAR(50) DEFAULT 'Random Forest',
    predicted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_cust_pred_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Fraud Predictions Table
CREATE TABLE fraud_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount DOUBLE NOT NULL,
    transaction_hour INT NOT NULL,
    distance_from_home DOUBLE NOT NULL,
    distance_from_last_transaction DOUBLE NOT NULL,
    ratio_to_median_purchase_price DOUBLE NOT NULL,
    repeat_retailer INT NOT NULL,
    used_chip INT NOT NULL,
    used_pin_number INT NOT NULL,
    online_order INT NOT NULL,
    fraud_prediction INT NOT NULL,
    fraud_probability DOUBLE NOT NULL,
    model_used VARCHAR(50) DEFAULT 'ANN Deep Learning',
    predicted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_fraud_pred_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. System Logs Table
CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    level VARCHAR(20) DEFAULT 'INFO',
    details TEXT,
    ip_address VARCHAR(45),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_log_level (level),
    INDEX idx_log_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. User Activity Table
CREATE TABLE activity (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    activity_type VARCHAR(50) NOT NULL,
    description VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_act_user (user_id),
    INDEX idx_act_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed Initial Data
-- Initial Admin User (password: admin123 -> pbkdf2 hash)
INSERT INTO users (username, email, password_hash, role) VALUES 
('admin', 'admin@enterprise.com', 'scrypt:32768:8:1$vB87kQ2R5kG$0e2b3e414c1d4287ff27d2c388efd5240eb72bd164fbc75fa98bfcecb499e9000a6e382b6dfd5ebbdcfc70ffbd25ef7ecb476e336e9ff9ee8863f6805178553f', 'admin'),
('john_doe', 'john@enterprise.com', 'scrypt:32768:8:1$vB87kQ2R5kG$0e2b3e414c1d4287ff27d2c388efd5240eb72bd164fbc75fa98bfcecb499e9000a6e382b6dfd5ebbdcfc70ffbd25ef7ecb476e336e9ff9ee8863f6805178553f', 'user');

-- Sample Activity Records
INSERT INTO activity (user_id, activity_type, description) VALUES
(1, 'SYSTEM_INIT', 'Database schema initialized successfully.'),
(1, 'USER_REGISTER', 'Admin account generated.'),
(2, 'USER_REGISTER', 'User john_doe registered.');

-- Sample Log Entry
INSERT INTO logs (user_id, action, level, details, ip_address) VALUES
(1, 'DATABASE_SEED', 'INFO', 'Initial seed data inserted into enterprise_ai_db.', '127.0.0.1');
