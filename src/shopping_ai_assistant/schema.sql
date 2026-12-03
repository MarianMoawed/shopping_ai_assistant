PRAGMA foreign_keys = ON;

CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    preferences TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0,
    description TEXT,
    image_url TEXT
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    total_price REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'confirmed',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

INSERT INTO users (name, email, preferences) VALUES
('Sara Ahmed', 'sara@example.com', 'Prefers wireless electronics, neutral colors, budget under $150'),
('Omar Hassan', 'omar@example.com', 'Likes mechanical keyboards, ergonomic gear, dark gray/black'),
('Mona Khaled', 'mona@example.com', 'Interested in home office accessories and eco-friendly materials');

INSERT INTO products (name, category, price, stock, description, image_url) VALUES
('Sony WH-CH720N Wireless Headphones', 'Electronics', 98.00, 15, 'Lightweight noise-canceling over-ear wireless headphones.', 'https://example.com/images/sony_headphones.jpg'),
('Keychron K2 Mechanical Keyboard', 'Electronics', 79.99, 10, '75% layout compact wireless mechanical keyboard.', 'https://example.com/images/keychron_k2.jpg'),
('Logitech MX Master 3S Mouse', 'Electronics', 99.00, 20, 'Ergonomic wireless mouse with quiet clicks.', 'https://example.com/images/mx_master_3s.jpg'),
('Bamboo Laptop Stand', 'Office', 34.50, 30, 'Eco-friendly ventilated bamboo riser for laptops.', 'https://example.com/images/bamboo_stand.jpg'),
('Minimalist Desk Lamp', 'Home', 45.00, 12, 'Dimmable LED desk lamp with USB charging port.', 'https://example.com/images/desk_lamp.jpg');

INSERT INTO orders (user_id, product_id, quantity, total_price, status) VALUES
(1, 1, 1, 98.00, 'delivered'),
(1, 4, 1, 34.50, 'shipped'),
(2, 2, 1, 79.99, 'delivered'),
(2, 3, 1, 99.00, 'confirmed'),
(3, 5, 2, 90.00, 'delivered');

INSERT INTO reviews (product_id, user_id, rating, comment) VALUES
(1, 1, 5, 'Super comfortable and great noise cancellation for the price.'),
(1, 2, 4, 'Solid battery life, sound quality is very balanced.'),
(2, 2, 5, 'Best compact keyboard I have used for coding.'),
(3, 2, 5, 'Ergonomics are unmatched for long work sessions.'),
(4, 1, 4, 'Sturdy and looks clean on my desk.'),
(5, 3, 5, 'Love the adjustable warmth settings.');