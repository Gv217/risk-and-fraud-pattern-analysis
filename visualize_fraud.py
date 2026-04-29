import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_visualizations():
    print("Loading transaction data...")
    if not os.path.exists('scored_transactions.csv'):
        print("Error: scored_transactions.csv not found.")
        return
        
    df = pd.read_csv('scored_transactions.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # 1. Risk Score Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['risk_score'], bins=20, kde=True, color='red')
    plt.title('Distribution of Transaction Risk Scores')
    plt.xlabel('Risk Score (0-100)')
    plt.ylabel('Frequency')
    plt.axvline(70, color='black', linestyle='--', label='High Risk Threshold (70)')
    plt.legend()
    plt.savefig('risk_score_distribution.png', bbox_inches='tight')
    plt.close()
    
    # 2. Amount vs Risk Scatter
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='amount', y='risk_score', hue='status', style='transaction_type', data=df, alpha=0.6)
    plt.title('Transaction Amount vs Risk Score')
    plt.xlabel('Transaction Amount ($)')
    plt.ylabel('Risk Score')
    plt.xscale('log')
    plt.savefig('amount_vs_risk.png', bbox_inches='tight')
    plt.close()
    
    # 3. Time of Day Anomalies
    plt.figure(figsize=(10, 6))
    df['hour'] = df['timestamp'].dt.hour
    sns.boxplot(x='hour', y='amount', data=df)
    plt.title('Transaction Amounts by Hour of Day')
    plt.xlabel('Hour of Day (0-23)')
    plt.ylabel('Amount ($)')
    plt.yscale('log')
    plt.savefig('time_of_day_amounts.png', bbox_inches='tight')
    plt.close()
    
    print("Visualizations saved as PNG files: risk_score_distribution.png, amount_vs_risk.png, time_of_day_amounts.png.")

if __name__ == "__main__":
    create_visualizations()
