"""
Fertilizer & Pesticide Sales Dashboard
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Fertilizer & Pesticide Sales Dashboard", page_icon="🌾", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("sales_data.csv")
    df['Date'] = pd.to_datetime(df['Date'])
    inv = pd.read_csv("outputs/inventory_recommendations.csv")
    return df, inv

df, inv = load_data()

st.title("🌾 Fertilizer & Pesticide Sales Dashboard")
st.caption("Betul, Madhya Pradesh — agri-input dealership sales analysis (2024–2025)")

# --- Sidebar filters ---
st.sidebar.header("Filters")
season_filter = st.sidebar.multiselect("Season", options=df['Season'].unique(), default=list(df['Season'].unique()))
crop_filter = st.sidebar.multiselect("Crop Type", options=df['Crop_Type'].unique(), default=list(df['Crop_Type'].unique()))
type_filter = st.sidebar.multiselect("Product Type", options=df['Product_Type'].unique(), default=list(df['Product_Type'].unique()))

filtered = df[
    df['Season'].isin(season_filter) &
    df['Crop_Type'].isin(crop_filter) &
    df['Product_Type'].isin(type_filter)
]

# --- KPI row ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"₹{filtered['Revenue_INR'].sum():,.0f}")
col2.metric("Total Transactions", f"{len(filtered):,}")
col3.metric("Total Units Sold", f"{filtered['Quantity_Sold'].sum():,}")

st.divider()

# --- Top products chart ---
st.subheader("Top Products (filtered)")
top = (filtered.groupby('Product_Name')['Revenue_INR'].sum()
       .sort_values(ascending=False).head(10).reset_index())
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=top, y='Product_Name', x='Revenue_INR', hue='Product_Name', palette='YlOrBr_r', legend=False, ax=ax)
ax.set_xlabel("Revenue (₹)")
ax.set_ylabel("")
st.pyplot(fig)

# --- Monthly trend ---
st.subheader("Monthly Revenue Trend")
monthly = filtered.groupby(filtered['Date'].dt.to_period('M'))['Revenue_INR'].sum()
st.line_chart(monthly.astype(float))

# --- Crop x Product table ---
st.subheader("Revenue by Crop Type")
crop_summary = (filtered.groupby('Crop_Type')['Revenue_INR'].sum()
                .sort_values(ascending=False).reset_index())
st.dataframe(crop_summary, use_container_width=True)

st.divider()

# --- Inventory recommendations ---
st.subheader("📦 Inventory Recommendations")
def highlight_status(val):
    if 'UNDER' in val:
        return 'background-color: #fdecea; color: #9a3324'
    elif 'OVER' in val:
        return 'background-color: #fdf3e3; color: #a9752f'
    return 'background-color: #eaf5ee; color: #2f6b4f'

st.dataframe(inv.style.map(highlight_status, subset=['Status']), use_container_width=True)

st.caption("Rule: <1 month of stock cover = Understocked · >3 months = Overstocked · else Healthy")
