
-- ==========================================
-- WIREMIT TRANSFER SERVICE
-- DATABASE QUERIES
-- ==========================================


-- 1. Get all customers
SELECT
    id,
    full_name,
    email,
    created_at
FROM customers;


-- 2. Get all recipients for a specific customer
SELECT
    r.id,
    r.full_name,
    r.phone
FROM recipients r
WHERE r.customer_id = 1;


-- 3. Get full transfer details
SELECT
    t.id,
    c.full_name AS sender_name,
    r.full_name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.status,
    t.created_at
FROM transfers t
JOIN customers c ON t.customer_id = c.id
JOIN recipients r ON t.recipient_id = r.id
ORDER BY t.created_at DESC;


-- 4. Calculate total volume sent per customer
SELECT
    c.full_name,
    COUNT(t.id) AS total_transfers,
    COALESCE(SUM(t.amount), 0) AS total_sent
FROM customers c
LEFT JOIN transfers t ON c.id = t.customer_id
GROUP BY c.id, c.full_name;


-- 5. List PENDING transfers older than 1 hour
-- Include customer and recipient names
SELECT
    t.id AS transfer_id,
    c.full_name AS customer_name,
    r.full_name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.status,
    t.created_at
FROM transfers t
JOIN customers c ON t.customer_id = c.id
JOIN recipients r ON t.recipient_id = r.id
WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY t.created_at ASC;


-- 6. Total amount and total fees per customer this month
-- Highest total amount first
SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    COALESCE(SUM(t.amount), 0) AS total_amount,
    COALESCE(SUM(t.fee), 0) AS total_fees
FROM customers c
LEFT JOIN transfers t
    ON c.id = t.customer_id
    AND t.created_at >= DATE_TRUNC('month', CURRENT_DATE)
    AND t.created_at < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC;


-- 7. List customers who have never sent a transfer
SELECT
    c.id,
    c.full_name,
    c.email
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM transfers t
    WHERE t.customer_id = c.id
)
ORDER BY c.full_name;
