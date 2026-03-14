-- 1. Create Database
CREATE DATABASE IF NOT EXISTS InventoryDB;
USE InventoryDB;

-- 2. Create Products Table (With all necessary columns)
CREATE TABLE Products (
    p_id INT PRIMARY KEY AUTO_INCREMENT,
    p_name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50),
    cost_price DECIMAL(10, 2) DEFAULT 0.00,
    price DECIMAL(10, 2) NOT NULL, -- This is Sale Price
    stock_qty INT NOT NULL DEFAULT 0,
    min_limit INT DEFAULT 5
);

-- 3. Create Sales Table (With profit column)
CREATE TABLE Sales (
    sale_id INT PRIMARY KEY AUTO_INCREMENT,
    p_id INT,
    sale_qty INT NOT NULL,
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2),
    profit DECIMAL(10, 2) DEFAULT 0.00,
    FOREIGN KEY (p_id) REFERENCES Products(p_id) ON DELETE CASCADE
);

-- 4. Create Users Table (For Authentication)
CREATE TABLE Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
);

-- 5. Insert Sample Data into Products
INSERT INTO Products (p_name, category, cost_price, price, stock_qty) 
VALUES
('Mouse', 'Electronics', 400.00, 500.00, 20),
('Computer', 'Electronics', 45000.00, 50000.00, 25),
('Vivoy20', 'Electronics', 22000.00, 25000.00, 20),
('iPhone', 'Electronics', 45000.00, 50000.00, 10),
('CPU', 'Electronics', 4000.00, 5000.00, 15);

-- 6. Insert Sample Admin User (Optional)
INSERT INTO Users (username, password) VALUES ('Aman', 'aman@123');

-- 7. Verification Queries (Useful for testing)
-- View all products
SELECT * FROM Products;

-- Check Daily Sales Summary
SELECT COUNT(sale_id) AS Total_Sales, SUM(total_amount) AS Total_Revenue 
FROM Sales 
WHERE DATE(sale_date) = CURDATE();