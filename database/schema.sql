-- ============================================================
-- Expense Manager – Schema (safe to run on existing database)
-- ============================================================

CREATE DATABASE IF NOT EXISTS expense_manager;
USE expense_manager;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Original expenses table (create if not exists)
CREATE TABLE IF NOT EXISTS expenses (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    expense_date  DATE NOT NULL,
    amount        DECIMAL(10,2) NOT NULL,
    category      VARCHAR(50) NOT NULL,
    notes         TEXT,
    user_id       INT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Add user_id column to existing expenses table (safe – skips if already exists)
SET @dbname = DATABASE();
SET @tablename = 'expenses';
SET @columnname = 'user_id';
SET @preparedStatement = (
    SELECT IF(
        (
            SELECT COUNT(*) FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = @dbname
              AND TABLE_NAME   = @tablename
              AND COLUMN_NAME  = @columnname
        ) > 0,
        'SELECT 1',
        CONCAT('ALTER TABLE expenses ADD COLUMN user_id INT, ADD CONSTRAINT fk_expenses_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE')
    )
);
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;
