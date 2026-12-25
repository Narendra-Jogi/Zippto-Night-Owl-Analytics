-- Run once on a MySQL 8.0+ server in Workbench.
-- Use a new schema. If this name is taken, choose a fresh name in both scripts.
CREATE DATABASE zippto_practice_v11 CHARACTER SET utf8mb4;
USE zippto_practice_v11;

CREATE TABLE orders (
    order_id VARCHAR(40), customer_id VARCHAR(40), store_id VARCHAR(40),
    rider_id VARCHAR(40), city VARCHAR(100), created_at VARCHAR(60),
    source_system VARCHAR(50), status VARCHAR(40), gmv DECIMAL(14,2),
    discount DECIMAL(14,2), delivery_fee DECIMAL(14,2), promo_code VARCHAR(100),
    promised_minutes VARCHAR(20), delivered_minutes VARCHAR(20), is_test VARCHAR(12),
    INDEX idx_order (order_id)
);
CREATE TABLE stores (
    store_id VARCHAR(40) PRIMARY KEY, city VARCHAR(100), night_enabled VARCHAR(12)
);
CREATE TABLE cost_rider_by_hour (
    `hour` INT PRIMARY KEY, rider_cost_per_order DECIMAL(10,2)
);
CREATE TABLE experiment_assignment (
    customer_id VARCHAR(40) PRIMARY KEY, experiment_group VARCHAR(40),
    assigned_at VARCHAR(60)
);