-- schema.sql
-- Author: James Gaddis
-- The Crescendo: appointments, products, change_appointment waiting for staff to approve

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    item     TEXT NOT NULL,
    status   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    name  TEXT PRIMARY KEY,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_appointment (
    number      INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id    TEXT NOT NULL,
    new_address TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'under review'
);

INSERT OR IGNORE INTO appointments (appointment_id, customer, item, status) VALUES
    ('A100', 'Arthur Morgan', 'cello', 'in progress'),
    ('A101', 'Hilary Hahn', 'violin', 'Ready for pickup'),
    ('A102', 'Yo-Yo Ma', 'cello', 'in queue'),
    ('A103', 'Chris McDuffie', 'bass', 'in queue'),
    ('A104', 'John Viola', 'viola', 'in progress'),
    ('A105', 'Andrea Szar', 'Bow', 'Ready for pickup');

INSERT OR IGNORE INTO products (name, price, stock) VALUES
    ('Violin', 450.00, 12),
    ('Viola', 500.00, 4),
    ('Bow', 250.00, 5),
    ('Cello', 750.00, 6),
    ('Bass', 1000.00, 3),
    ('Rosin', 20.00, 15),
    ('Case', 150.00, 8),
    ('Violin Strings', 50.00, 20);