import pandas as pd
import numpy as np
import os

def generate_regional_forecast():
    os.makedirs('data', exist_ok=True)
    dates = pd.date_range(start="2025-01-01", periods=31)
    regions = ['TPAC:1', 'AS-EU:2', 'AS-ME:3', 'OTHERS:4']
    products = ['IP', 'IPD', 'IPF', 'OTHERS', 'FICP', 'IE', 'IED', 'IEF']
    
    data = []
    for d in dates:
        # Prediction Parameters (The Three Pillars)
        promo = 1 if d.dayofweek in [4, 5] else 0
        sentiment_score = np.random.uniform(3.0, 5.0)
        sustainability_factor = np.random.uniform(0.7, 1.0) # Sustainability metric
        
        for reg in regions:
            reg_mult = 1.4 if 'AS-EU' in reg else 0.8 if 'OTHERS' in reg else 1.1
            for prod in products:
                base_w = np.random.randint(2000, 5000)
                
                # Logic: Weight = Base * Region * Promo * Sentiment * Sustainability
                weight = base_w * reg_mult * (1 + promo * 0.25) * (sentiment_score / 4.0) * sustainability_factor
                
                # Weekend E-commerce boost for consumer products
                if d.dayofweek >= 5 and prod in ['FICP', 'OTHERS']:
                    weight *= 1.3
                
                data.append({
                    'DATE': d.strftime('%Y-%m-%d'),
                    'REGION_DETAILS': reg,
                    'PRODUCT_TYPE': prod,
                    'NET_WEIGHT_DEMAND': round(weight, 2),
                    'PROMO_FLAG': promo,
                    'SENTIMENT_SCORE': round(sentiment_score, 2),
                    'SUSTAINABILITY_FACTOR': round(sustainability_factor, 2)
                })
    
    pd.DataFrame(data).to_csv('data/regional_demand.csv', index=False)
    print("Forecast Data Generated with Promo, Sentiment, and Sustainability parameters.")

if __name__ == '__main__':
    generate_regional_forecast()
