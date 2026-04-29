@echo off
echo ==============================================
echo   Risk and Fraud Pattern Analytics Pipeline
echo ==============================================
echo.

echo [1/4] Generating Synthetic Data and Anomalies...
python data_generator.py
echo.

echo [2/4] Executing Python Risk Scoring Engine...
python fraud_analytics.py
echo.

echo [3/4] Formatting Excel Outputs (Compliance Reports)...
python excel_reporter.py
echo.

echo [4/4] Rendering Fraud Data Visualizations...
python visualize_fraud.py
echo.

echo ==============================================
echo Pipeline Execution Complete! All Data Generated.
echo Check your folder for updated CSVs, XLSX, and PNGs!
echo ==============================================
pause
