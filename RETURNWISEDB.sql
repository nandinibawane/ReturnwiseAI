SHOW TABLES;
SELECT
    o.order_id,
    o.order_status,
    o.delivery_date,
    p.product_name,
    p.returnable,
    DATEDIFF(CURDATE(), o.delivery_date) AS days_since_delivery
FROM orders o
JOIN products p
    ON o.product_id = p.product_id
WHERE o.order_status = 'Delivered'
  AND p.returnable = 1
  AND o.delivery_date IS NOT NULL
  AND DATEDIFF(CURDATE(), o.delivery_date) BETWEEN 0 AND 7;
  
  SELECT * FROM products;
  SELECT * FROM customers;

CREATE DATABASE returnwisedb;

USE returnwisedb;
#CUSTOMER TABLE-ID,NAME,EMAIL,PHONE NO,ACCOUNT CREATON TIME
CREATE TABLE customers (
    cust_id INT PRIMARY KEY AUTO_INCREMENT,
    cust_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

#PRODUCTS TABLE-ID,NAME,CATEGORY,PRICE,CANRETURN?
CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100),
    price DECIMAL(10,2) NOT NULL,
    returnable BOOLEAN DEFAULT TRUE
);

#ORDERS TABLE-ORDERID,CUSSTID,PRODID,QUANTITY,ORDER AND DELIVERY DATE,ORDER STATUS,PAYMENT STATUS
CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    cust_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT DEFAULT 1,
    order_date DATE NOT NULL,
    delivery_date DATE,
    order_status VARCHAR(30),
    payment_status VARCHAR(30),

    FOREIGN KEY (cust_id) REFERENCES customers(cust_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

#RETURN POLICY-POLICYID,PRODCATEGORY,CANRETURNDAYS,WHATCONDITION,REFUNDAVAILOREXCHANGE
CREATE TABLE return_policies (
    policy_id INT PRIMARY KEY AUTO_INCREMENT,
    product_category VARCHAR(100) UNIQUE,
    return_window_days INT NOT NULL,
    conditions TEXT,
    refund_available BOOLEAN DEFAULT TRUE
);

#TICKET RAISE -ID,CUSTOID,ORDERID,COMPLAINT,COMPLAINTCategory,prioptise,postive /neg feedback,ticket resolvestatus,when ticketcreted
CREATE TABLE support_tickets (
    ticket_id INT PRIMARY KEY AUTO_INCREMENT,
    cust_id INT NOT NULL,
    order_id INT,
    complaint TEXT NOT NULL,
    category VARCHAR(100),
    priority VARCHAR(30),
    sentiment VARCHAR(30),
    ticket_status VARCHAR(30) DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (cust_id) REFERENCES customers(cust_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE return_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    return_reason VARCHAR(255) NOT NULL,
    request_date DATE NOT NULL,
    request_status VARCHAR(30) DEFAULT 'Pending',
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE refunds (
    refund_id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL UNIQUE,
    refund_amount DECIMAL(10,2) NOT NULL,
    refund_status VARCHAR(30) DEFAULT 'Pending',
    refund_date DATE NULL,
    FOREIGN KEY (request_id)
        REFERENCES return_requests(request_id)
);




SHOW TABLES; #5 table-customer,order,product,return policy,ticketraise

#sample data in customer tables
INSERT INTO customers (cust_name, email, phone)
VALUES
('Rahul Sharma', 'rahul@gmail.com', '9876543210'),
('Priya Patil', 'priya@gmail.com', '9876543211'),
('Amit Verma', 'amit@gmail.com', '9876543212'),
('Sneha Kulkarni', 'sneha@gmail.com', '9876543213'),
('Arjun Mehta', 'arjun@gmail.com', '9876543214');

#insert in products table
INSERT INTO products (product_name, category, price, returnable)
VALUES
('Dell Inspiron Laptop', 'Electronics', 55000, TRUE),
('Samsung Galaxy Phone', 'Electronics', 25000, TRUE),
('Nike Running Shoes', 'Fashion', 4500, TRUE),
('Wooden Study Table', 'Furniture', 8000, TRUE),
('Wireless Mouse', 'Accessories', 1200, FALSE);

#insert data into orders table
INSERT INTO orders
(cust_id, product_id, quantity, order_date, delivery_date, order_status, payment_status)
VALUES
(1, 1, 1, '2026-12-10', '2026-12-12', 'Delivered', 'Paid'),
(2, 2, 1, '2026-12-01', '2026-12-03', 'Delivered', 'Paid'),
(3, 3, 2, '2026-12-15', NULL, 'Shipped', 'Paid'),
(4, 4, 1, '2026-12-05', '2026-12-08', 'Delivered', 'Paid'),
(5, 5, 1, '2026-12-14', '2026-12-16', 'Delivered', 'Paid');
INSERT INTO orders
(cust_id, product_id, quantity, order_date, delivery_date, order_status, payment_status)
VALUES
(1, 1, 1, CURDATE(), CURDATE(), 'Delivered', 'Paid');
#this are fictional policies not actual
INSERT INTO return_policies
(product_category, return_window_days, conditions, refund_available)
VALUES
('Electronics', 7, 'Must be returned with original packaging.', TRUE),
('Fashion', 15, 'Product must be unused and undamaged.', TRUE),
('Furniture', 10, 'Product must not be assembled or damaged.', TRUE),
('Accessories', 0, 'This product category is non-returnable.', FALSE);


INSERT INTO refunds
(request_id, refund_amount, refund_status, refund_date)
VALUES
(1, 55000.00, 'Pending', NULL);


SELECT * FROM customers;
SELECT * FROM products;
SELECT * FROM orders;
SELECT * FROM return_policies;
SELECT * FROM return_requests;




SELECT * FROM return_requests
WHERE order_id = 6;