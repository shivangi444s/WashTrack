-- WashTrack Database Schema

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    room_number TEXT NOT NULL,
    phone TEXT NOT NULL,
    pickup_slot TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending Pickup',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    item_type TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE
);

CREATE INDEX idx_orders_status ON orders (status);
CREATE INDEX idx_orders_slot ON orders (pickup_slot);
CREATE INDEX idx_order_items_order_id ON order_items (order_id);
