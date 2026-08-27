# Fertilizer & Pesticide Sales Analysis — Betul, MP

Analyzes agri-input dealership sales data to find seasonal demand patterns, correlate
products with crop types, and generate inventory reorder/reduction recommendations.

## 📁 Files

| File | What it is |
|---|---|
| `generate_dataset.py` | Generates the synthetic 2-year sales dataset (`sales_data.csv`) and current inventory snapshot (`current_inventory.csv`) |
| `sales_data.csv` | ~3,500 transactions: date, village, product, crop, season, quantity, revenue |
| `current_inventory.csv` | Current stock levels per product |
| `fertilizer_sales_analysis.py` | **Run this.** Full analysis: top products, seasonal breakdown, crop-product correlation, inventory recommendations |
| `app.py` | Interactive Streamlit dashboard with filters |
| `outputs/` | All generated charts and CSV reports (created after running the analysis script) |

## ▶️ How to run

```bash
pip install -r requirements.txt
python generate_dataset.py           # creates sales_data.csv & current_inventory.csv
python fertilizer_sales_analysis.py  # runs full analysis, creates outputs/
streamlit run app.py                 # launches interactive dashboard
```

## 📊 What the analysis covers

1. **Top-selling products overall** — by revenue and quantity
2. **Seasonal breakdown** — Kharif (Jun–Oct: Soybean, Cotton, Maize, Tur), Rabi (Nov–Mar: Wheat, Gram, Mustard), Zaid (Apr–May: Moong)
3. **Monthly trend** — visualizes the crop-cycle demand spikes
4. **Crop × Product correlation heatmap** — shows which products dominate spend for each crop
5. **Inventory health** — classifies each product as Understocked / Healthy / Overstocked based on months of stock cover, with suggested reorder quantities

## 📝 Key findings (from the generated sample data)

- **Kharif season top seller:** Urea
- **Rabi season top seller:** DAP (Di-Ammonium Phosphate)
- **Zaid season top seller:** Vermicompost
- Fertilizers generate roughly 3–4× more revenue than pesticides across all seasons in this dataset — consistent with real dealership patterns where fertilizer bags carry higher per-unit value.
- Several pesticide products (Chlorpyrifos, Emamectin Benzoate) run low stock cover relative to demand, while a couple of others (Profenofos, Carbendazim) are overstocked — see `outputs/inventory_recommendations.csv` for the full table.

## 📝 Note on the dataset

This dataset is **synthetically generated** to reflect realistic seasonal agri-input demand patterns for the Betul/MP region (crop calendar, product-crop matching, typical price ranges). Swap in real dealership sales records with matching column names to run the same analysis on actual data — the pipeline works unchanged.

## 🎤 For your report/presentation

- **Objective:** Identify seasonal demand patterns and optimize inventory to reduce overstock/understock
- **Method:** Transaction-level sales data aggregated by season, crop, and product; inventory classified by "months of stock cover" (current stock ÷ average monthly demand)
- **Key insight:** Demand is highly seasonal and crop-driven — inventory planning should be timed to crop sowing windows (stock Kharif inputs by May, Rabi inputs by September), not spread evenly across the year
- **Limitation:** Synthetic data approximates real patterns but real dealership records would reveal more precise, location-specific demand signals
