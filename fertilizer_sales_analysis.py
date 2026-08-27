"""
Fertilizer & Pesticide Sales Analysis
--------------------------------------
Analyzes agri-input sales data to find:
  1. Which products sell most, by season and by crop cycle
  2. How sales correlate with crop type
  3. Inventory recommendations (overstock/understock) based on demand vs current stock

Outputs: charts (PNG), summary tables (CSV), and a written recommendations report.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style("whitegrid")
OUT = "outputs"
os.makedirs(OUT, exist_ok=True)

# ============================================================
# STEP 1: LOAD DATA
# ============================================================
df = pd.read_csv("sales_data.csv")
inventory_df = pd.read_csv("current_inventory.csv")
df['Date'] = pd.to_datetime(df['Date'])
df['Month'] = df['Date'].dt.month
df['Month_Name'] = df['Date'].dt.strftime('%b')
df['Year'] = df['Date'].dt.year

print("Step 1: Loaded", df.shape[0], "transactions across", df['Date'].dt.to_period('M').nunique(), "months")

# ============================================================
# STEP 2: TOP-SELLING PRODUCTS OVERALL
# ============================================================
top_products = (df.groupby('Product_Name')
                   .agg(Total_Quantity=('Quantity_Sold', 'sum'),
                        Total_Revenue=('Revenue_INR', 'sum'),
                        Num_Transactions=('Transaction_ID', 'count'))
                   .sort_values('Total_Revenue', ascending=False)
                   .reset_index())
top_products.to_csv(f"{OUT}/top_products_overall.csv", index=False)
print("\nStep 2: Top 5 products by revenue:\n", top_products.head())

plt.figure(figsize=(10, 6))
top10 = top_products.head(10)
sns.barplot(data=top10, y='Product_Name', x='Total_Revenue', hue='Product_Name',
            palette='YlOrBr_r', legend=False)
plt.title("Top 10 Products by Revenue (2024-2025)")
plt.xlabel("Total Revenue (₹)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/top_products_overall.png", dpi=150)
plt.close()

# ============================================================
# STEP 3: SALES BY SEASON
# ============================================================
season_summary = (df.groupby(['Season', 'Product_Type'])
                     .agg(Total_Quantity=('Quantity_Sold', 'sum'),
                          Total_Revenue=('Revenue_INR', 'sum'))
                     .reset_index())
season_summary.to_csv(f"{OUT}/sales_by_season.csv", index=False)
print("\nStep 3: Sales by season & product type:\n", season_summary)

plt.figure(figsize=(9, 5.5))
sns.barplot(data=season_summary, x='Season', y='Total_Revenue', hue='Product_Type',
            palette=['#5a8f3c', '#c0562e'], order=['Kharif', 'Rabi', 'Zaid'])
plt.title("Revenue by Season & Product Type")
plt.ylabel("Total Revenue (₹)")
plt.tight_layout()
plt.savefig(f"{OUT}/revenue_by_season.png", dpi=150)
plt.close()

# Top product PER season (this is the key "which product sells most by season" answer)
top_per_season = (df.groupby(['Season', 'Product_Name'])['Revenue_INR']
                     .sum().reset_index()
                     .sort_values(['Season', 'Revenue_INR'], ascending=[True, False]))
top_per_season_best = top_per_season.groupby('Season').head(3)
top_per_season_best.to_csv(f"{OUT}/top_product_per_season.csv", index=False)
print("\nTop 3 products per season:\n", top_per_season_best)

# ============================================================
# STEP 4: MONTHLY SALES TREND (crop cycle visibility)
# ============================================================
monthly = df.groupby(df['Date'].dt.to_period('M'))['Revenue_INR'].sum().reset_index()
monthly['Date'] = monthly['Date'].astype(str)

plt.figure(figsize=(12, 5))
plt.plot(monthly['Date'], monthly['Revenue_INR'], marker='o', color='#a9752f', linewidth=2)
plt.title("Monthly Revenue Trend — Shows Crop-Cycle Seasonality")
plt.ylabel("Revenue (₹)")
plt.xticks(rotation=60, ha='right', fontsize=8)
plt.tight_layout()
plt.savefig(f"{OUT}/monthly_revenue_trend.png", dpi=150)
plt.close()

# ============================================================
# STEP 5: CROP-PRODUCT CORRELATION (heatmap of which products dominate which crop)
# ============================================================
pivot = df.pivot_table(index='Crop_Type', columns='Product_Name',
                        values='Revenue_INR', aggfunc='sum', fill_value=0)
# Normalize each row (crop) to show % share of that crop's spend going to each product
pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
pivot_pct.to_csv(f"{OUT}/crop_product_correlation.csv")

plt.figure(figsize=(14, 6))
sns.heatmap(pivot_pct, cmap='YlOrBr', annot=False, cbar_kws={'label': '% of crop spend'})
plt.title("Crop Type vs Product — % Share of Spend (row-normalized)")
plt.ylabel("Crop")
plt.xlabel("Product")
plt.xticks(rotation=45, ha='right', fontsize=8)
plt.tight_layout()
plt.savefig(f"{OUT}/crop_product_heatmap.png", dpi=150)
plt.close()
print("\nStep 5: Crop-product correlation heatmap saved")

# ============================================================
# STEP 6: INVENTORY PLANNING — Overstock / Understock detection
# ============================================================
# Rule: compare current stock to average monthly demand.
#   Stock covers < 1 month of demand   -> UNDERSTOCKED (risk of running out)
#   Stock covers > 3 months of demand  -> OVERSTOCKED (tying up capital/space)
#   Otherwise                          -> HEALTHY

inventory_df['Months_of_Stock_Cover'] = (
    inventory_df['Current_Stock'] / inventory_df['Avg_Monthly_Demand_Last2Yrs']
).round(2)

def classify_stock(months_cover):
    if months_cover < 1:
        return 'UNDERSTOCKED — reorder soon'
    elif months_cover > 3:
        return 'OVERSTOCKED — reduce next order'
    else:
        return 'HEALTHY'

inventory_df['Status'] = inventory_df['Months_of_Stock_Cover'].apply(classify_stock)

# Suggested reorder quantity: target 2 months of stock cover
inventory_df['Suggested_Reorder_Qty'] = np.maximum(
    0, (inventory_df['Avg_Monthly_Demand_Last2Yrs'] * 2 - inventory_df['Current_Stock']).round(0)
)

inventory_df = inventory_df.sort_values('Months_of_Stock_Cover')
inventory_df.to_csv(f"{OUT}/inventory_recommendations.csv", index=False)
print("\nStep 6: Inventory recommendations:\n", inventory_df.to_string(index=False))

plt.figure(figsize=(10, 6))
colors_map = {'UNDERSTOCKED — reorder soon': '#9a3324',
              'HEALTHY': '#2f6b4f',
              'OVERSTOCKED — reduce next order': '#a9752f'}
bar_colors = inventory_df['Status'].map(colors_map)
plt.barh(inventory_df['Product_Name'], inventory_df['Months_of_Stock_Cover'], color=bar_colors)
plt.axvline(1, color='gray', linestyle='--', linewidth=1)
plt.axvline(3, color='gray', linestyle='--', linewidth=1)
plt.xlabel("Months of Stock Cover")
plt.title("Inventory Health — Months of Stock Cover per Product")
plt.tight_layout()
plt.savefig(f"{OUT}/inventory_health_chart.png", dpi=150)
plt.close()

# ============================================================
# STEP 7: WRITTEN RECOMMENDATIONS REPORT
# ============================================================
understocked = inventory_df[inventory_df['Status'].str.contains('UNDER')]
overstocked = inventory_df[inventory_df['Status'].str.contains('OVER')]

report_lines = []
report_lines.append("FERTILIZER & PESTICIDE INVENTORY PLANNING — RECOMMENDATIONS")
report_lines.append("=" * 60)
report_lines.append(f"\nAnalysis period: {df['Date'].min().date()} to {df['Date'].max().date()}")
report_lines.append(f"Total transactions analyzed: {len(df)}")
report_lines.append(f"Total revenue: Rs. {df['Revenue_INR'].sum():,.2f}")

report_lines.append("\n--- TOP SELLING PRODUCT PER SEASON ---")
for season in ['Kharif', 'Rabi', 'Zaid']:
    top = top_per_season_best[top_per_season_best['Season'] == season].iloc[0]
    report_lines.append(f"{season}: {top['Product_Name']} (Rs. {top['Revenue_INR']:,.0f} revenue)")

report_lines.append("\n--- UNDERSTOCKED PRODUCTS (reorder soon) ---")
if len(understocked) > 0:
    for _, row in understocked.iterrows():
        report_lines.append(
            f"- {row['Product_Name']}: only {row['Months_of_Stock_Cover']} months of cover. "
            f"Suggest ordering {int(row['Suggested_Reorder_Qty'])} more units."
        )
else:
    report_lines.append("None — all products currently have adequate stock cover.")

report_lines.append("\n--- OVERSTOCKED PRODUCTS (reduce next order) ---")
if len(overstocked) > 0:
    for _, row in overstocked.iterrows():
        report_lines.append(
            f"- {row['Product_Name']}: {row['Months_of_Stock_Cover']} months of cover "
            f"(more than needed). Hold off on reordering."
        )
else:
    report_lines.append("None — no products are significantly overstocked.")

report_lines.append("\n--- GENERAL RECOMMENDATION ---")
report_lines.append(
    "Stock up on Kharif-season products (Soybean/Cotton-related fertilizers and pesticides) "
    "starting May, ahead of the June sowing rush. Stock up on Rabi-season products (Wheat/Gram-related) "
    "starting September, ahead of the November sowing window. Keep Zaid-season products (Moong) at "
    "minimal stock year-round, ordering only a small batch in March."
)

with open(f"{OUT}/recommendations_report.txt", "w") as f:
    f.write("\n".join(report_lines))

print("\n" + "\n".join(report_lines))
print(f"\n=== ANALYSIS COMPLETE. All outputs saved in '{OUT}/' ===")
