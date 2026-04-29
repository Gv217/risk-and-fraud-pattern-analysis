-- Risk & Fraud Pattern Analytics - SQL Queries

-- 1. Velocity Anomaly Detection
-- Identifies transactions where a customer has made an unusually high number of transactions within a 1-hour window.
SELECT 
    t1.customer_id,
    t1.transaction_id,
    t1.timestamp,
    t1.amount,
    COUNT(t2.transaction_id) as txn_count_1h
FROM transactions t1
JOIN transactions t2 
    ON t1.customer_id = t2.customer_id
    AND t2.timestamp BETWEEN datetime(t1.timestamp, '-1 hours') AND t1.timestamp
GROUP BY t1.transaction_id
HAVING txn_count_1h > 5
ORDER BY txn_count_1h DESC, t1.timestamp;

-- 2. Unusual Transaction Amounts
-- Detects transactions where the amount is significantly higher than the customer's average.
WITH CustomerStats AS (
    SELECT 
        customer_id,
        AVG(amount) as avg_amount
    FROM transactions
    GROUP BY customer_id
)
SELECT 
    t.customer_id,
    t.transaction_id,
    t.timestamp,
    t.amount,
    s.avg_amount
FROM transactions t
JOIN CustomerStats s ON t.customer_id = s.customer_id
WHERE t.amount > (s.avg_amount * 3) AND t.amount > 1000
ORDER BY t.amount DESC;

-- 3. Abnormal Frequency Patterns / Night Time Withdrawals
-- Flags large withdrawals that happen between 12 AM and 5 AM.
SELECT 
    customer_id,
    transaction_id,
    timestamp,
    amount,
    transaction_type,
    recipient_country
FROM transactions
WHERE cast(strftime('%H', timestamp) as integer) >= 0 
  AND cast(strftime('%H', timestamp) as integer) <= 5
  AND amount > 5000
ORDER BY amount DESC;

-- 4. IP/Device Clustering Anomaly (Mule Rings)
-- Detects when multiple distinct customers share the same IP address or Device ID
SELECT 
    ip_address,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(transaction_id) as total_transactions,
    SUM(amount) as total_volume
FROM transactions
GROUP BY ip_address
HAVING unique_customers > 2
ORDER BY unique_customers DESC, total_transactions DESC;
