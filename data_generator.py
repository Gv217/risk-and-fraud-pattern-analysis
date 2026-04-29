import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_customers(num_customers=1000):
    countries = ['US', 'UK', 'CA', 'AU', 'IN', 'NG', 'RU'] # Include some risky ones for rules
    customers = []
    
    for i in range(1, num_customers + 1):
        customers.append({
            'customer_id': f'C{i:05d}',
            'age': np.random.randint(18, 80),
            'country': np.random.choice(countries, p=[0.5, 0.2, 0.1, 0.05, 0.1, 0.025, 0.025]),
            'join_date': datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1000)),
            'account_balance': round(np.random.uniform(100, 50000), 2)
        })
    return pd.DataFrame(customers)

def generate_transactions(customers_df, num_transactions=20000):
    customer_ids = customers_df['customer_id'].tolist()
    
    # Base transactions
    transactions = []
    start_date = datetime(2023, 1, 1)
    
    for i in range(1, num_transactions + 1):
        cid = np.random.choice(customer_ids)
        t_time = start_date + timedelta(minutes=np.random.randint(0, 500000)) # roughly 1 year
        amount = round(np.random.lognormal(mean=3, sigma=1), 2) # mostly small sizes
        
        # Determine if recipient is likely new (random string) or common
        recip_id = f'R{np.random.randint(1, 5000):05d}'
        recip_country = np.random.choice(['US', 'UK', 'CA', 'AU', 'IN', 'NG', 'RU'])
        
        status = np.random.choice(['completed', 'failed'], p=[0.95, 0.05])
        
        # Simulate IPs and Devices
        ip_addr = f"{np.random.randint(1,255)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,255)}"
        device_id = f"DEV_{np.random.randint(1000, 9999)}"
        
        transactions.append({
            'transaction_id': f'T{len(transactions)+1:06d}',
            'customer_id': cid,
            'timestamp': t_time,
            'amount': amount,
            'recipient_account': recip_id,
            'recipient_country': recip_country,
            'transaction_type': np.random.choice(['transfer', 'payment', 'withdrawal']),
            'status': status,
            'ip_address': ip_addr,
            'device_id': device_id
        })
        
    transactions_df = pd.DataFrame(transactions)
    
    # --- Inject Anomalies (Fraud Patterns) ---
    
    # 1. Velocity Anomaly: Same customer, many transactions in a few minutes
    victim_id = np.random.choice(customer_ids)
    attack_time = datetime(2023, 6, 1, 14, 0)
    for i in range(15):
        transactions_df = pd.concat([transactions_df, pd.DataFrame([{
            'transaction_id': f'T_VEL_{i:03d}',
            'customer_id': victim_id,
            'timestamp': attack_time + timedelta(seconds=i*30),
            'amount': round(np.random.uniform(500, 1000), 2),
            'recipient_account': 'R_FRAUD_1',
            'recipient_country': 'RU',
            'transaction_type': 'transfer',
            'status': 'completed',
            'ip_address': '192.168.1.100',
            'device_id': 'DEV_FRAUD_1'
        }])], ignore_index=True)
        
    # 2. Large Amount Anomaly (Far beyond lognormal distribution)
    victim_id_2 = np.random.choice(customer_ids)
    transactions_df = pd.concat([transactions_df, pd.DataFrame([{
        'transaction_id': f'T_AMT_001',
        'customer_id': victim_id_2,
        'timestamp': datetime(2023, 8, 15, 3, 0), # Night time
        'amount': 45000.00,
        'recipient_account': 'R_FRAUD_2',
        'recipient_country': 'NG',
        'transaction_type': 'withdrawal',
        'status': 'completed',
        'ip_address': '203.0.113.45',
        'device_id': 'DEV_FRAUD_2'
    }])], ignore_index=True)
    
    # 3. High failure rate for a customer
    victim_id_3 = np.random.choice(customer_ids)
    attack_time_3 = datetime(2023, 11, 10, 23, 0)
    for i in range(8):
        transactions_df = pd.concat([transactions_df, pd.DataFrame([{
            'transaction_id': f'T_FAIL_{i:03d}',
            'customer_id': victim_id_3,
            'timestamp': attack_time_3 + timedelta(minutes=i*2),
            'amount': round(np.random.uniform(100, 300), 2),
            'recipient_account': 'R_FRAUD_3',
            'recipient_country': 'US',
            'transaction_type': 'payment',
            'status': 'failed',
            'ip_address': '198.51.100.22',
            'device_id': 'DEV_FRAUD_3'
        }])], ignore_index=True)
        
    # 4. IP Clustering Anomaly: Multiple different customers using the exact same IP
    fraud_ip = '185.15.54.22'
    fraud_device = 'DEV_MULE_RING'
    mule_customers = np.random.choice(customer_ids, 5, replace=False)
    cluster_time = datetime(2023, 9, 20, 16, 0)
    for idx, m_cid in enumerate(mule_customers):
        transactions_df = pd.concat([transactions_df, pd.DataFrame([{
            'transaction_id': f'T_CLUST_{idx:03d}',
            'customer_id': m_cid,
            'timestamp': cluster_time + timedelta(minutes=idx*5),
            'amount': round(np.random.uniform(2000, 4000), 2),
            'recipient_account': 'R_FRAUD_4',
            'recipient_country': 'US',
            'transaction_type': 'transfer',
            'status': 'completed',
            'ip_address': fraud_ip,
            'device_id': fraud_device
        }])], ignore_index=True)

    transactions_df = transactions_df.sort_values(by='timestamp').reset_index(drop=True)
    return transactions_df

def main():
    print("Generating synthetic customers...")
    customers_df = generate_customers(1000)
    
    print("Generating synthetic transactions and injecting anomalies...")
    transactions_df = generate_transactions(customers_df, 20000)
    
    print("Saving to local SQLite database 'fraud_detection.db'...")
    conn = sqlite3.connect('fraud_detection.db')
    
    customers_df.to_sql('customers', conn, if_exists='replace', index=False)
    transactions_df.to_sql('transactions', conn, if_exists='replace', index=False)
    
    conn.close()
    
    # Also save as CSV as a backup / for easy Excel integration if preferred
    customers_df.to_csv('customers.csv', index=False)
    transactions_df.to_csv('transactions.csv', index=False)
    
    print(f"Data generation complete! {len(customers_df)} customers and {len(transactions_df)} transactions created.")

if __name__ == '__main__':
    main()
