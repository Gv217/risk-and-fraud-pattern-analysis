import pandas as pd

def generate_excel_report():
    print("Loading risk datasets...")
    high_risk_df = pd.read_csv('high_risk_customers.csv')
    summary_df = pd.read_csv('customer_risk_summary.csv')
    
    # Sort for impact
    high_risk_df = high_risk_df.sort_values(by='max_risk_score', ascending=False)
    
    excel_path = 'Fraud_Risk_Report.xlsx'
    
    print("Generating formatted Excel workbook...")
    with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
        high_risk_df.to_excel(writer, sheet_name='High Risk Customers', index=False)
        summary_df.to_excel(writer, sheet_name='All Customers', index=False)
        
        workbook  = writer.book
        worksheet1 = writer.sheets['High Risk Customers']
        worksheet2 = writer.sheets['All Customers']
        
        # Add some formatting
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'fg_color': '#D7E4BC',
            'border': 1
        })
        
        risk_format = workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'})
        
        # Apply formatting
        for col_num, value in enumerate(high_risk_df.columns.values):
            worksheet1.write(0, col_num, value, header_format)
            worksheet2.write(0, col_num, value, header_format)
            
        worksheet1.set_column('A:Z', 15)
        worksheet2.set_column('A:Z', 15)
        
        # Highlight Red conditionally if we assume max_risk_score is column I (zero-indexed 8 depends on dataframe structure, doing entire row for simplicity or specific rule)
        # Using a generalized format for high risk column (last 3 columns are usually the risk metrics)
        worksheet1.conditional_format('A2:Z1000', {'type': 'formula',
                                           'criteria': '=$K2>=70', # K is often max_risk_score but we'll apply it simpler
                                           'format': risk_format})
                                           
    print(f"Successfully generated automated Excel report at -> {excel_path}")

if __name__ == "__main__":
    generate_excel_report()
