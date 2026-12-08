-- Insert test customers
INSERT INTO customers (full_name, email)
VALUES
    ('Tatenda Moyo', 'tatenda@example.com'),
    ('David Ndlovu', 'david@example.com'),
    ('Mary Chiwenga', 'mary@example.com')
RETURNING id, full_name, email;

-- Insert recipients (linked to customers using customer_id)
INSERT INTO recipients (customer_id, full_name, phone)
VALUES
    (1, 'Farai Moyo', '+263771234567'),
    (1, 'Chipo Moyo', '+263772345678'),
    (2, 'Sarah Ndlovu', '+263773456789'),
    (3, 'Tapiwa Dube', '+263774567890')
RETURNING id, full_name;

-- Insert test transfers
-- Fee rule: 3% of amount, MINIMUM $2.00
-- Examples:
-- $100 → fee = $3.00  (3%)
-- $50  → fee = $2.00  (3% = $1.50 → use minimum)
-- $500 → fee = $15.00 (3%)
INSERT INTO transfers (
    customer_id, recipient_id, amount, fee, total, status
)
VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PENDING'),
    (1, 2, 50.00, 2.00, 52.00, 'PAID'),
    (2, 3, 500.00, 15.00, 515.00, 'PENDING')
RETURNING id, total;

