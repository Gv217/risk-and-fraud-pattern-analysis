import pandas as pd
import numpy as np
import sqlite3

def load_data():
    conn = sqlite3.connect('fraud_detection.db')
    customers_df = pd.read_sql("SELECT * FROM customers", conn)
    transactions_df = pd.read_sql("SELECT * FROM transactions", conn)
    conn.close()
    
    transactions_df['timestamp'] = pd.to_datetime(transactions_df['timestamp'])
    return customers_df, transactions_df

def detect_outliers_statistical(df):
    """ Detects outliers using Z-score and IQR methods based on amount """
    df = df.copy()
    
    # Method 1: Z-Score (grouped by customer)
    df['customer_amount_mean'] = df.groupby('customer_id')['amount'].transform('mean')
    df['customer_amount_std'] = df.groupby('customer_id')['amount'].transform('std').fillna(0)
    
    # Add a small epsilon to avoid division by zero
    df['z_score'] = (df['amount'] - df['customer_amount_mean']) / (df['customer_amount_std'] + 1e-9)
    df['is_zscore_outlier'] = df['z_score'] > 3.0
    
    # Method 2: IQR (Global)
    Q1 = df['amount'].quantile(0.25)
    Q3 = df['amount'].quantile(0.75)
    IQR = Q3 - Q1
    upper_bound = Q3 + 1.5 * IQR
    df['is_iqr_outlier'] = df['amount'] > upper_bound
    
    return df

def apply_rule_based_scoring(df):
    """
    Applies conditional rules to calculate a risk score (0-100).
    Rules:
    - High amount (>90th percentile) = +20
    - Night time (12am-5am) = +20
    - Risky country ('NG', 'RU') = +30 (if recipient is)
    - Failed transaction = +15
    - Multiple transactions in short time (Velocity) = +30
    """
    df = df.copy()
    df['risk_score'] = 0
    df['risk_reasons'] = ""

    amount_90th = df['amount'].quantile(0.90)
    
    # Rule 1: High amount
    mask_amount = df['amount'] > amount_90th
    df.loc[mask_amount, 'risk_score'] += 20
    df.loc[mask_amount, 'risk_reasons'] += "High Amount; "
    
    # Rule 2: Night Time
    mask_night = df['timestamp'].dt.hour.between(0, 5)
    df.loc[mask_night, 'risk_score'] += 20
    df.loc[mask_night, 'risk_reasons'] += "Night Time (0-5 AM); "
    
    # Rule 3: Risky Country
    risky_countries = ['NG', 'RU']
    mask_country = df['recipient_country'].isin(risky_countries)
    df.loc[mask_country, 'risk_score'] += 30
    df.loc[mask_country, 'risk_reasons'] += "Risky Recipient Country; "
    
    # Rule 4: Failed Transaction
    mask_fail = df['status'] == 'failed'
    df.loc[mask_fail, 'risk_score'] += 15
    df.loc[mask_fail, 'risk_reasons'] += "Failed Transaction; "
    
    # Rule 5: Velocity (Calculated using rolling window)
    # Count transactions in the past 1 hours for the same customer
    df = df.sort_values(by=['customer_id', 'timestamp'])
    
    # Safe velocity computation using rolling on timestamp
    txn_counts = df.groupby('customer_id').rolling('1h', on='timestamp')['transaction_id'].count().values
    df['txn_count_1h'] = txn_counts
    
    mask_velocity = df['txn_count_1h'] > 5
    df.loc[mask_velocity, 'risk_score'] += 30
    df.loc[mask_velocity, 'risk_reasons'] += "High Velocity; "
    
    # Rule 6: Device/IP Clustering
    # Identify IPs used by more than 2 distinct customers
    ip_customer_counts = df.groupby('ip_address')['customer_id'].nunique()
    clustered_ips = ip_customer_counts[ip_customer_counts > 2].index
    
    mask_cluster = df['ip_address'].isin(clustered_ips)
    df.loc[mask_cluster, 'risk_score'] += 40
    df.loc[mask_cluster, 'risk_reasons'] += "IP shared by multiple accounts; "
    
    # Cap score at 100
    df.loc[df['risk_score'] > 100, 'risk_score'] = 100
    
    return df

def aggregate_customer_risk(transactions_df, customers_df):
    """
    Aggregates risk at customer level and assigns a Risk Tier.
    """
    agg_df = transactions_df.groupby('customer_id').agg(
        total_transactions=('transaction_id', 'count'),
        total_amount=('amount', 'sum'),
        avg_risk_score=('risk_score', 'mean'),
        max_risk_score=('risk_score', 'max'),
        failed_transactions=('status', lambda x: (x=='failed').sum())
    ).reset_index()
    
    # Merge with base customer data
    final_df = pd.merge(customers_df, agg_df, on='customer_id', how='left')
    final_df = final_df.fillna(0)
    
    # Define Risk Tiers
    def get_tier(row):
        if row['max_risk_score'] >= 70 or row['avg_risk_score'] > 40:
            return 'High'
        elif row['max_risk_score'] >= 40 or row['avg_risk_score'] > 20:
            return 'Medium'
        return 'Low'
        
    final_df['risk_tier'] = final_df.apply(get_tier, axis=1)
    
    return final_df

def main():
    print("Loading data...")
    customers_df, transactions_df = load_data()
    
    print("Running statistical anomaly detection (Z-score & IQR)...")
    transactions_df = detect_outliers_statistical(transactions_df)
    
    print("Applying rule-based risk scoring...")
    transactions_df = apply_rule_based_scoring(transactions_df)
    
    print("Aggregating customer risk...")
    customer_risk_df = aggregate_customer_risk(transactions_df, customers_df)
    
    print("Exporting flagged customer lists (High Risk)...")
    high_risk_customers = customer_risk_df[customer_risk_df['risk_tier'] == 'High']
    high_risk_customers.to_csv('high_risk_customers.csv', index=False)
    
    # Export full user set for pivot tables
    customer_risk_df.to_csv('customer_risk_summary.csv', index=False)
    
    # Also export scored transactions
    transactions_df.to_csv('scored_transactions.csv', index=False)
    
    print(f"Exported {len(high_risk_customers)} high-risk customers.")
    print("Process complete! Check the exported CSV files.")

if __name__ == '__main__':
    main()
