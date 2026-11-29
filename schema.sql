-- schema.sql
-- Author: James Gaddis
-- The Crescendo: appointments, products, change_appointment waiting for staff to approve

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    item TEXT NOT NULL,
    status TEXT NOT NULL,
    availability TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_appointment (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id TEXT NOT NULL,
    new_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'under review'
);

CREATE TABLE IF NOT EXISTS products (
    name  TEXT PRIMARY KEY,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
);

INSERT OR IGNORE INTO appointments
    (appointment_id, customer, item, status, availability)
VALUES
    ('A100', 'Arthur Morgan', 'cello', 'in progress', '3:00 PM'),
    ('A101', 'Hilary Hahn', 'violin', 'Ready for pickup', '1:00 PM'),
    ('A102', 'Yo-Yo Ma', 'cello', 'in queue', '2:00 PM'),
    ('A103', 'Chris McDuffie', 'bass', 'in queue', '4:00 PM'),
    ('A104', 'John Viola', 'viola', 'in progress', '10:00 AM'),
    ('A105', 'Andrea Szar', 'Bow', 'Ready for pickup', '11:00 AM');

INSERT OR IGNORE INTO products (name, price, stock) VALUES
    ('Violin', 450.00, 12),
    ('Viola', 500.00, 4),
    ('Bow', 250.00, 5),
    ('Cello', 750.00, 6),
    ('Bass', 1000.00, 3),
    ('Rosin', 20.00, 15),
    ('Case', 150.00, 8),
    ('Violin Strings', 50.00, 20);