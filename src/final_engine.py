import pandas as pd
import numpy as np
import os

def run_gold_engine():
    input_path = 'data/optimized_forecast.csv'
    if not os.path.exists(input_path):
        print("Error: Run demand_shaper.py first.")
        return

    df = pd.read_csv(input_path)
    os.makedirs('outputs', exist_ok=True)
    
    # Standard FedEx Base Rates (USD per lb)
    base_rates = {
        'IP': 4.50, 'IPD': 4.20, 'IPF': 5.00,
        'IE': 2.80, 'IED': 2.50, 'IEF': 3.10,
        'FICP': 3.50, 'OTHERS': 1.75
    }

    results = []
    for _, row in df.iterrows():
        # Calculate Load Factor (Weight / Capacity)
        lf = (row['ACTUAL_NET_WEIGHT'] / row['PLANNED_CAPACITY']) * 100
        
        # CALIBRATED CORPORATE MULTIPLIER (Defensible ROI) 
        if lf >= 92:
            # SURGE ZONE: Capped at 1.35x to protect Customer Loyalty
            multiplier = round(1.15 + (lf - 92) * 0.02, 3)
        elif 70 <= lf < 92:
            # OPTIMAL ZONE: Moderate yield capture (1.02x to 1.10x)
            multiplier = round(1.02 + (lf - 70) * 0.003, 3)
        elif 50 <= lf < 70:
            # STABLE ZONE: Market equilibrium
            multiplier = 1.0
        else:
            # PROMO ZONE: Discount limited to 0.90 to cover variable costs
            multiplier = round(0.96 - (50 - lf) * 0.004, 3)
        
        # HARD CAPS FOR MARKET REALISM 
        # Prevents extreme pricing that would cause "Customer Churn"
        multiplier = max(0.90, min(1.35, multiplier))
        
        # Financial Calculations
        p_rate = base_rates.get(row['PRODUCT_TYPE'], 2.00)
        base_rev = row['ACTUAL_NET_WEIGHT'] * p_rate
        opt_rev = base_rev * multiplier
        
        # Volumetric Analysis (Void Position Tracking)
        # 1 standard pallet position assumed at 140 lbs
        void_pos = max(0, int((row['PLANNED_CAPACITY'] - row['ACTUAL_NET_WEIGHT']) // 140))
        
        # Strategic Prescriptions
        if multiplier > 1.0:
            diff = round(opt_rev - base_rev, 2)
            presc = f"UPSELL: High demand ({round(lf,1)}%). Yield optimized at {multiplier}x."
        elif multiplier < 1.0:
            presc = f"PROMO: Capacity surplus ({round(lf,1)}%). {void_pos} void units discounted."
        else:
            presc = f"STABLE: Load Factor within buffer. Standard pricing applied."

        results.append({
            'DATE': row['FLIGHT_ZULU_DATE'],
            'REGION': row['REGION_DETAILS'],
            'FLIGHT_NO': row['FLIGHT_NUMBER'],
            'PRODUCT': row['PRODUCT_TYPE'],
            'WEIGHT_LBS': row['ACTUAL_NET_WEIGHT'],
            'LOAD_FACTOR': round(lf, 2),
            'BASE_REVENUE': round(base_rev, 2),
            'OPTIMIZED_REVENUE': round(opt_rev, 2),
            'REVENUE_DIFF': round(opt_rev - base_rev, 2),
            'MULTIPLIER': multiplier,
            'PRESCRIPTION': presc
        })
        
    pd.DataFrame(results).to_csv('outputs/FINAL_FEDEX_GOLD_LAYER.csv', index=False)
    print("Final Engine Complete: Calibrated ROI Logic Applied.")

if __name__ == '__main__':
    run_gold_engine()
