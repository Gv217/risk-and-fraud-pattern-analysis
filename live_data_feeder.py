import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
import time
import random

# Import the existing analytics module
import fraud_analytics

def generate_live_transaction():
    conn = sqlite3.connect('fraud_detection.db')
    cursor = conn.cursor()
    
    # Get a random existing customer
    cursor.execute("SELECT customer_id FROM customers ORDER BY RANDOM() LIMIT 1")
    row = cursor.fetchone()
    if not row:
        print("No customers found in DB. Ensure generation script was run first.")
        conn.close()
        return
    customer_id = row[0]
    
    # Get latest transaction id to increment
    cursor.execute("SELECT transaction_id FROM transactions ORDER BY rowid DESC LIMIT 1")
    last_id_str = cursor.fetchone()[0]
    # Handle id formats
    try:
        last_id = int(''.join(filter(str.isdigit, last_id_str)))
    except:
        last_id = random.randint(100000, 999999)
        
    new_txn_id = f'T{last_id + 1:06d}'
    
    # 20% chance to generate an anomaly (high amount)
    is_anomaly = random.random() < 0.2
    
    if is_anomaly:
        amount = round(np.random.uniform(10000, 50000), 2)
        print(f"🚨 Injecting Anomaly! ${amount} for {customer_id}")
    else:
        amount = round(np.random.lognormal(mean=3, sigma=1), 2)
        
    t_time = datetime.now()
    
    recip_id = f'R{np.random.randint(1, 5000):05d}'
    recip_country = np.random.choice(['US', 'UK', 'CA', 'AU', 'IN', 'NG', 'RU'])
    status = np.random.choice(['completed', 'failed'], p=[0.95, 0.05])
    ip_addr = f"{np.random.randint(1,255)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,255)}"
    device_id = f"DEV_{np.random.randint(1000, 9999)}"
    
    cursor.execute("""
        INSERT INTO transactions (transaction_id, customer_id, timestamp, amount, recipient_account, recipient_country, transaction_type, status, ip_address, device_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_txn_id, customer_id, t_time.strftime("%Y-%m-%d %H:%M:%S"), amount, recip_id, recip_country, 'transfer', status, ip_addr, device_id))
    
    conn.commit()
    conn.close()
    
    print(f"[{t_time.strftime('%H:%M:%S')}] Inserted new transaction {new_txn_id}: ${amount}")

def run_feeder():
    print("Starting Live Data Feeder...")
    while True:
        try:
            # Generate 1-3 transactions
            for _ in range(random.randint(1, 3)):
                generate_live_transaction()
                
            # Re-run scoring pipeline quietly
            print("Re-scoring transactions (simulating real-time AI)...")
            customers_df, transactions_df = fraud_analytics.load_data()
            transactions_df = fraud_analytics.detect_outliers_statistical(transactions_df)
            transactions_df = fraud_analytics.apply_rule_based_scoring(transactions_df)
            customer_risk_df = fraud_analytics.aggregate_customer_risk(transactions_df, customers_df)
            
            transactions_df.to_csv('scored_transactions.csv', index=False)
            customer_risk_df.to_csv('customer_risk_summary.csv', index=False)
            
            wait_time = random.randint(4, 8)
            print(f"Live data updated successfully. Waiting {wait_time}s...\n")
            time.sleep(wait_time)
        except Exception as e:
            print(f"Error in feeder: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run_feeder()
