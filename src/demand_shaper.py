import pandas as pd
import numpy as np
import os

def run_demand_shaper():
    # Load the demand data generated 
    df = pd.read_csv('data/regional_demand.csv')
    
    p_map = {'IP': 'P', 'IPD': 'P', 'IPF': 'P', 'IE': 'O', 'IED': 'O', 'IEF': 'O', 'FICP': 'O', 'OTHERS': 'E'}
    regional_assets = {
        'TPAC:1': {'P': 13000, 'O': 16000, 'E': 9000},
        'AS-EU:2': {'P': 16000, 'O': 19000, 'E': 11000},
        'AS-ME:3': {'P': 11000, 'O': 13000, 'E': 7000},
        'OTHERS:4': {'P': 9000, 'O': 11000, 'E': 14000}
    }
    
    final_rows = []
    for (date, region), group in df.groupby(['DATE', 'REGION_DETAILS']):
        is_weekend = pd.to_datetime(date).dayofweek >= 5
        
        for fleet_cat in ['P', 'O', 'E']:
            fleet_prods = [p for p, c in p_map.items() if c == fleet_cat]
            f_group = group[group['PRODUCT_TYPE'].isin(fleet_prods)]
            total_f_demand = f_group['NET_WEIGHT_DEMAND'].sum()
            
            base_cap = regional_assets[region][fleet_cat]
            needs_boost = total_f_demand > (base_cap * 0.92)
            
            reg_id = region.split(':')[1]
            f_no = f"{fleet_cat}-{reg_id}0"
            
            active_flights = [{'f_no': f_no, 'info': f"{fleet_cat} {'WEEKEND' if is_weekend else 'REGULAR'}", 'cap': base_cap}]
            if needs_boost:
                active_flights.append({'f_no': f"{f_no}B", 'info': f"{fleet_cat} BOOST", 'cap': base_cap * 0.6})
            
            for f in active_flights:
                for _, p_row in f_group.iterrows():
                    share = 0.75 if needs_boost and 'BOOST' not in f['info'] else 0.25 if 'BOOST' in f['info'] else 1.0
                    weight = p_row['NET_WEIGHT_DEMAND'] * share
                    
                    final_rows.append({
                        'FLIGHT_ZULU_DATE': date,
                        'REGION_DETAILS': region,
                        'FLIGHT_NUMBER': f['f_no'],
                        'CATEGORY_INFO': f['info'],
                        'PRODUCT_TYPE': p_row['PRODUCT_TYPE'],
                        'ACTUAL_NET_WEIGHT': round(weight, 2), # This is the missing key
                        'PLANNED_CAPACITY': f['cap'] // len(fleet_prods)
                    })
                    
    pd.DataFrame(final_rows).to_csv('data/optimized_forecast.csv', index=False)
    print("Demand Shaper complete: 'ACTUAL_NET_WEIGHT' created.")

if __name__ == '__main__':
    run_demand_shaper()
