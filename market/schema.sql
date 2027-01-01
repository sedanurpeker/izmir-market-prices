CREATE TABLE products (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    unit TEXT NOT NULL
);

CREATE TABLE prices (
    product_id TEXT NOT NULL REFERENCES products (id),
    day TEXT NOT NULL,
    low REAL NOT NULL CHECK (low > 0),
    high REAL NOT NULL,
    price REAL NOT NULL,
    PRIMARY KEY (product_id, day),
    CHECK (low <= high)
) WITHOUT ROWID;

-- Last price of each product and the price one week, four weeks and one year before.
-- The market is closed on Sundays, so the newest price until that day is used.
CREATE VIEW latest_prices AS
WITH newest AS (
    SELECT product_id, MAX(day) AS day FROM prices GROUP BY product_id
)
SELECT products.*, prices.day, prices.low, prices.high, prices.price,
    (SELECT old.price FROM prices AS old WHERE old.product_id = prices.product_id
        AND old.day BETWEEN DATE(prices.day, '-14 days') AND DATE(prices.day, '-7 days') ORDER BY old.day DESC LIMIT 1) AS week_ago,
    (SELECT old.price FROM prices AS old WHERE old.product_id = prices.product_id
        AND old.day BETWEEN DATE(prices.day, '-35 days') AND DATE(prices.day, '-28 days') ORDER BY old.day DESC LIMIT 1) AS month_ago,
    (SELECT old.price FROM prices AS old WHERE old.product_id = prices.product_id
        AND old.day BETWEEN DATE(prices.day, '-372 days') AND DATE(prices.day, '-365 days') ORDER BY old.day DESC LIMIT 1) AS year_ago
FROM newest
JOIN prices USING (product_id, day)
JOIN products ON products.id = prices.product_id;
