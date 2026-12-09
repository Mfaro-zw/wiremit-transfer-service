
-- Insert test customers
INSERT INTO customers (full_name, email)
VALUES
    ('Tatenda Moyo', 'tatenda@example.com'),
    ('David Ndlovu', 'david@example.com'),
    ('Mary Chiwenga', 'mary@example.com'),
    ('Obey Chingaya', 'obey@example.com');

-- Insert recipients
INSERT INTO recipients (customer_id, full_name, phone)
VALUES
    (1, 'Farai Moyo', '+263771234567'),
    (1, 'Chipo Moyo', '+263772345678'),
    (2, 'Sarah Ndlovu', '+263773456789'),
    (3, 'Tapiwa Dube', '+263774567890');

-- Insert 10 test transfers
INSERT INTO transfers (
    customer_id,
    recipient_id,
    amount,
    fee,
    total,
    status,
    created_at
)
VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PENDING',
     CURRENT_TIMESTAMP - INTERVAL '3 hours'),

    (1, 2, 50.00, 2.00, 52.00, 'PAID',
     CURRENT_TIMESTAMP - INTERVAL '2 days'),

    (2, 3, 500.00, 15.00, 515.00, 'PENDING',
     CURRENT_TIMESTAMP - INTERVAL '30 minutes'),

    (3, 4, 10.00, 2.00, 12.00, 'FAILED',
     CURRENT_TIMESTAMP - INTERVAL '5 days'),

    (1, 1, 200.00, 6.00, 206.00, 'CANCELLED',
     CURRENT_TIMESTAMP - INTERVAL '4 days'),

    (2, 3, 75.00, 2.25, 77.25, 'PAID',
     CURRENT_TIMESTAMP - INTERVAL '1 day'),

    (3, 4, 1000.00, 30.00, 1030.00, 'PENDING',
     CURRENT_TIMESTAMP - INTERVAL '2 hours'),

    (1, 2, 150.00, 4.50, 154.50, 'FAILED',
     CURRENT_TIMESTAMP - INTERVAL '8 days'),

    (2, 3, 60.00, 2.00, 62.00, 'PENDING',
     CURRENT_TIMESTAMP - INTERVAL '10 minutes'),

    (3, 4, 250.00, 7.50, 257.50, 'PAID',
     CURRENT_TIMESTAMP - INTERVAL '6 days');


