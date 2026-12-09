CREATE TABLE customers (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recipients (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(30) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
UNIQUE (id, customer_id)
);
CREATE TABLE transfers (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    recipient_id INTEGER NOT NULL, recipients(id),
    amount NUMERIC(12,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee NUMERIC(12,2) NOT NULL CHECK (fee >= 2.00),
    total NUMERIC(12,2) NOT NULL,
    status VARCHAR(10) NOT NULL CHECK (
        status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')
    ),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (recipient_id, customer_id)
    REFERENCES recipients(id, customer_id),
    CHECK (total = amount + fee)
);
