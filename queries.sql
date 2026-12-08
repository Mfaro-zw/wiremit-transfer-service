-- 1. Get all customers
SELECT id, full_name, email, created_at FROM customers;

-- 2. Get all recipients for a specific customer
SELECT 
    r.id, r.full_name, r.phone 
FROM recipients r
WHERE r.customer_id = 1;

-- 3. Get full transfer details (join all 3 tables!)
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
    SUM(t.amount) AS total_sent
FROM customers c
LEFT JOIN transfers t ON c.id = t.customer_id
GROUP BY c.id, c.full_name;
