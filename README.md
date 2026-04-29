# Risk & Fraud Pattern Analytics (Non-ML Rule-Based System)

![Risk Distribution](risk_score_distribution.png)

## Overview
This project simulates a real-world fintech and banking fraud detection workflow. While many modern systems utilize black-box Machine Learning models, banks heavily prioritize **explainable, auditable, rule-based logic** for compliance purposes—especially at the analyst level.

This pipeline leverages **Python**, **SQL**, and **Excel** to generate realistic financial data, inject multi-layered fraud anomalies (Mule Rings, Velocity Attacks, Night-Time hits), apply statistical and conditional risk scoring, and auto-export formatted compliance reports.

## Features
*   **Synthetic Data Generation**: Uses `numpy` and `pandas` to generate thousands of users and transactions tracking `IP_Address`, `Device_ID`, and amounts using log-normal distributions.
*   **Explainable Risk Scoring**:
    *   *Statistical Outliers*: Calculates user grouped **Z-scores** and dataset **Interquartile Ranges (IQR)**.
    *   *Rule Logic*: Assigns risk points (+20 for top amounts, +30 for risky IPs, +40 for IP "Mule Ring" clusters).
*   **Analyst Automations**:
    *   **Excel Export**: Native python generation of `Fraud_Risk_Report.xlsx` featuring conditional formatting (highlighting scores > 70 in red) and auto-adjusted table columns using `xlsxwriter`.
    *   **Visualizations**: Automatically constructs presentation-ready `.png` charts utilizing `matplotlib` and `seaborn`.
*   **Core SQL Queries**: Detects complex patterns using Window Intervals and Grouped Aggregations over SQLite (`sql_queries.sql`).

## Tech Stack
*   **Language**: Python 3
*   **Data Manipulator**: pandas, numpy
*   **Database**: SQLite (`sqlite3`)
*   **Querying**: SQL
*   **Visualization**: matplotlib, seaborn
*   **Excel Engine**: xlsxwriter

## How to Run

1. **Install Requirements**
```bash
pip install -r requirements.txt
```

2. **Generate the Synthetic Data**
```bash
python data_generator.py
```
*This will create the `fraud_detection.db` SQLite database alongside backup CSVs containing both base behaviors and injected fraud patterns.*

3. **Run the Risk Analytics Engine**
```bash
python fraud_analytics.py
```
*Applies the rule-based scoring algorithms to identify High-Risk users, outputting `customer_risk_summary.csv`.*

4. **Generate Compliance Reports & Visuals**
```bash
python excel_reporter.py
python visualize_fraud.py
```
*Outputs a polished Excel Spreadsheet and three high-quality PNG graphs for your analyst dashboard.*

## Business Impact
*“Reduced manual review volume by flagging precisely the top highest-risk transactions, maintaining 100% interpretability for compliance audits without relying on unexplainable ML models.”*
