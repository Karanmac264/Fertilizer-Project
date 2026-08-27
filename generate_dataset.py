"""
Generates a realistic synthetic dataset of fertilizer & pesticide sales
for a Betul (Madhya Pradesh) agri-input dealership, spanning 2 years,
with realistic seasonal patterns tied to India's crop calendar:

    Kharif season (Jun-Oct)  -> Soybean, Cotton, Maize, Pigeon Pea (Tur)
    Rabi season   (Nov-Mar)  -> Wheat, Gram (Chana), Mustard
    Zaid season   (Apr-May)  -> Moong, Vegetables (short summer crop)

Products are matched to the crops that actually use them, and sales
volume is boosted in the months that crop is being sown/growing,
mirroring how a real dealership's sales data would look.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# ---------------------------------------------------------------
# 1. Reference data: crops, their season, and the products they use
# ---------------------------------------------------------------
CROPS = {
    'Soybean':    {'season': 'Kharif', 'sow_months': [6, 7]},
    'Cotton':     {'season': 'Kharif', 'sow_months': [6, 7]},
    'Maize':      {'season': 'Kharif', 'sow_months': [6, 7]},
    'Tur (Pigeon Pea)': {'season': 'Kharif', 'sow_months': [6, 7]},
    'Wheat':      {'season': 'Rabi',   'sow_months': [11, 12]},
    'Gram (Chana)': {'season': 'Rabi', 'sow_months': [10, 11]},
    'Mustard':    {'season': 'Rabi',   'sow_months': [10, 11]},
    'Moong':      {'season': 'Zaid',   'sow_months': [4]},
}

# Product catalog: (Product Name, Type, which crops commonly use it, base popularity)
PRODUCTS = [
    ("Urea",                         "Fertilizer", ['Wheat', 'Maize', 'Cotton', 'Soybean'], 1.6),
    ("DAP (Di-Ammonium Phosphate)",  "Fertilizer", ['Wheat', 'Soybean', 'Gram (Chana)', 'Mustard'], 1.5),
    ("NPK 12:32:16",                 "Fertilizer", ['Cotton', 'Soybean', 'Maize'], 1.2),
    ("MOP (Muriate of Potash)",      "Fertilizer", ['Cotton', 'Wheat', 'Maize'], 0.9),
    ("Single Super Phosphate (SSP)", "Fertilizer", ['Gram (Chana)', 'Mustard', 'Wheat'], 0.8),
    ("Zinc Sulphate",                "Fertilizer", ['Wheat', 'Soybean', 'Maize'], 0.6),
    ("Vermicompost",                 "Fertilizer", ['Soybean', 'Wheat', 'Moong', 'Cotton'], 0.5),

    ("Imidacloprid 17.8% SL",        "Pesticide",  ['Cotton', 'Soybean', 'Tur (Pigeon Pea)'], 1.1),
    ("Chlorpyrifos 20% EC",          "Pesticide",  ['Soybean', 'Cotton', 'Maize'], 1.0),
    ("Glyphosate 41% SL",            "Pesticide",  ['Cotton', 'Soybean', 'Wheat'], 0.9),
    ("Mancozeb 75% WP (Fungicide)",  "Pesticide",  ['Wheat', 'Gram (Chana)', 'Soybean', 'Mustard'], 0.85),
    ("Profenofos 50% EC",            "Pesticide",  ['Cotton', 'Tur (Pigeon Pea)'], 0.7),
    ("Emamectin Benzoate 5% SG",     "Pesticide",  ['Cotton', 'Maize', 'Tur (Pigeon Pea)'], 0.6),
    ("Carbendazim 50% WP",           "Pesticide",  ['Wheat', 'Gram (Chana)', 'Mustard', 'Moong'], 0.55),
]

VILLAGES = ['Betul Bazar', 'Multai', 'Athner', 'Chicholi', 'Shahpur',
            'Bhainsdehi', 'Ghoradongri', 'Prabhat Pattan']

# ---------------------------------------------------------------
# 2. Generate daily-ish transaction records across 2 years
# ---------------------------------------------------------------
records = []
start_date = pd.Timestamp('2024-01-01')
end_date = pd.Timestamp('2025-12-31')
all_dates = pd.date_range(start_date, end_date, freq='D')

record_id = 1
for date in all_dates:
    month = date.month

    # Determine which crops are "active" (being sown/tended) this month
    # A crop's demand ramps up 1 month before sowing and stays elevated for ~4 months
    active_crops = []
    for crop, info in CROPS.items():
        for sow_month in info['sow_months']:
            months_from_sow = (month - sow_month) % 12
            if months_from_sow <= 3:  # active window: sow month + 3 following months
                active_crops.append(crop)
                break

    if not active_crops:
        active_crops = list(CROPS.keys())  # off-season baseline (low activity, all crops)

    # Number of transactions today scales with how many crops are active
    n_transactions = np.random.poisson(lam=2.2 + 0.8 * len(active_crops))

    for _ in range(n_transactions):
        crop = np.random.choice(active_crops)

        # Pick a product weighted toward ones relevant to this crop
        weights = []
        for name, ptype, crops_used, pop in PRODUCTS:
            w = pop * (2.5 if crop in crops_used else 0.15)
            weights.append(w)
        weights = np.array(weights) / sum(weights)
        product_idx = np.random.choice(len(PRODUCTS), p=weights)
        product_name, product_type, _, _ = PRODUCTS[product_idx]

        season = CROPS[crop]['season']
        village = np.random.choice(VILLAGES)

        # Quantity & price vary by product type
        if product_type == 'Fertilizer':
            qty = max(1, int(np.random.gamma(shape=3, scale=6)))  # bags
            unit = 'Bag (50kg)'
            price = np.round(np.random.normal(1350, 150), 2)
        else:
            qty = max(1, int(np.random.gamma(shape=2, scale=2.5)))  # bottles/packets
            unit = 'Bottle/Packet'
            price = np.round(np.random.normal(650, 120), 2)

        price = max(price, 100)
        revenue = round(qty * price, 2)

        records.append({
            'Transaction_ID': f'TXN{record_id:06d}',
            'Date': date.strftime('%Y-%m-%d'),
            'Village': village,
            'Product_Name': product_name,
            'Product_Type': product_type,
            'Crop_Type': crop,
            'Season': season,
            'Unit': unit,
            'Quantity_Sold': qty,
            'Unit_Price_INR': price,
            'Revenue_INR': revenue
        })
        record_id += 1

df = pd.DataFrame(records)

# ---------------------------------------------------------------
# 3. Add a current inventory snapshot (for the overstock/understock analysis)
# ---------------------------------------------------------------
inventory_records = []
for name, ptype, crops_used, pop in PRODUCTS:
    total_sold = df[df['Product_Name'] == name]['Quantity_Sold'].sum()
    avg_monthly_demand = total_sold / 24  # 2 years = 24 months

    # Simulate a somewhat-random current stock level (some overstocked, some understocked)
    stock_factor = np.random.choice([0.3, 0.6, 0.9, 1.5, 2.2, 3.5, 4.5],
                                     p=[0.15, 0.15, 0.15, 0.2, 0.15, 0.1, 0.1])
    current_stock = int(avg_monthly_demand * stock_factor)

    inventory_records.append({
        'Product_Name': name,
        'Product_Type': ptype,
        'Current_Stock': current_stock,
        'Avg_Monthly_Demand_Last2Yrs': round(avg_monthly_demand, 1)
    })

inventory_df = pd.DataFrame(inventory_records)

# ---------------------------------------------------------------
# 4. Save
# ---------------------------------------------------------------
df.to_csv('sales_data.csv', index=False)
inventory_df.to_csv('current_inventory.csv', index=False)

print("Sales dataset created:", df.shape)
print(df.head())
print("\nInventory snapshot created:", inventory_df.shape)
print(inventory_df.head())
print("\nDate range:", df['Date'].min(), "to", df['Date'].max())
print("\nTotal revenue: Rs.", df['Revenue_INR'].sum())
