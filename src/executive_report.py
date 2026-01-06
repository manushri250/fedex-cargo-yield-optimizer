import pandas as pd
import os

def create_report():
    input_file = 'outputs/FINAL_FEDEX_GOLD_LAYER.csv'
    if not os.path.exists(input_file):
        print("Error: Run final_engine.py first.")
        return

    df = pd.read_csv(input_file)
    os.makedirs('outputs', exist_ok=True)

    # CALCULATIONS
    total_base = df['BASE_REVENUE'].sum()
    total_opt = df['OPTIMIZED_REVENUE'].sum()
    lift = df['REVENUE_DIFF'].sum()
    lift_pct = (lift / total_base) * 100
    avg_lf = df['LOAD_FACTOR'].mean()
    
    # Strategy counts
    strategy_counts = df['PRESCRIPTION'].apply(lambda x: x.split(':')[0]).value_counts()
    
    # Regional breakdown
    reg_summary = df.groupby('REGION').agg({
        'REVENUE_DIFF': 'sum',
        'LOAD_FACTOR': 'mean',
        'WEIGHT_LBS': 'sum'
    }).reset_index()

    # GENERATE TEXT REPORT 
    report_text = f"""
==========================================================
      FEDEX OPSIUM GOLD LAYER: EXECUTIVE SUMMARY
==========================================================
PERIOD ANALYZED: 31 Days (Jan 2025)
TOTAL CARGO VOLUME: {df['WEIGHT_LBS'].sum():,.2f} LBS
AVERAGE FLEET UTILIZATION (LF): {avg_lf:.2f}%

FINANCIAL IMPACT:
----------------------------------------------------------
TOTAL BASE REVENUE:      ${total_base:,.2f}
TOTAL OPTIMIZED REVENUE: ${total_opt:,.2f}
TOTAL REVENUE LIFT:      ${lift:,.2f}
ROI IMPROVEMENT:         {lift_pct:.2f}%

STRATEGY EXECUTION:
----------------------------------------------------------
UPSELL (Surge Pricing):  {strategy_counts.get('UPSELL', 0)} instances
PROMO (Discounting):     {strategy_counts.get('PROMO', 0)} instances
STABLE (Base Pricing):   {strategy_counts.get('STABLE', 0)} instances

REGIONAL RANKING (BY PROFIT LIFT):
{reg_summary.sort_values(by='REVENUE_DIFF', ascending=False).to_string(index=False)}
==========================================================
"""
    with open('outputs/EXECUTIVE_ANALYTICS_REPORT.txt', 'w') as f:
        f.write(report_text)

    #GENERATE CSV SUMMARY
    reg_summary.to_csv('outputs/REGIONAL_KPI_SUMMARY.csv', index=False)
    
    print("Executive Summary (.txt) and Regional KPIs (.csv) generated in /outputs folder.")

if __name__ == '__main__':
    create_report()
