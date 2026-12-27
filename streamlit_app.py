
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Zippto - Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto – Night Owl Analytics")
st.caption("Business Performance | Orders | Discounts | Delivery Analytics")

# Load dataset
file_path = Path(__file__).parent / "final_zippto_data.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(file_path)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["delivered_minutes"] = pd.to_numeric(
        df["delivered_minutes"], errors="coerce"
    )
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# Remove test orders
df = df[df["is_test"].astype(str).str.lower() != "true"].copy()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(df["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

if selected_city != "All":
    df = df[df["city"] == selected_city]

sources = ["All"] + sorted(df["source_system"].dropna().unique().tolist())
selected_source = st.sidebar.selectbox("Order Source", sources)

if selected_source != "All":
    df = df[df["source_system"] == selected_source]

# Date filter
valid_dates = df["created_at"].dropna()

if not valid_dates.empty:
    start_date = st.sidebar.date_input(
        "Start Date", valid_dates.min().date()
    )
    end_date = st.sidebar.date_input(
        "End Date", valid_dates.max().date()
    )

    df = df[
        (df["created_at"].dt.date >= start_date) &
        (df["created_at"].dt.date <= end_date)
    ]

if df.empty:
    st.warning("No orders available for the selected filters.")
    st.stop()

delivered = df[df["status"] == "DELIVERED"].copy()
refunded = df[df["status"] == "REFUNDED"].copy()

# Navigation
page = st.sidebar.radio(
    "Navigate",
    [
        "Executive Overview",
        "City Performance",
        "Discount Analysis",
        "Order Explorer"
    ]
)

# Page 1: Executive Overview
if page == "Executive Overview":
    st.header("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Orders", f"{len(df):,}")
    c2.metric("Delivered Orders", f"{len(delivered):,}")
    c3.metric("Refunded Orders", f"{len(refunded):,}")
    c4.metric(
        "Total Delivered GMV",
        f"₹{delivered['gmv'].sum():,.2f}"
    )

    c5, c6, c7 = st.columns(3)

    c5.metric(
        "Average Order Value",
        f"₹{delivered['gmv'].mean():,.2f}"
        if not delivered.empty else "₹0"
    )

    c6.metric(
        "Total Discounts",
        f"₹{delivered['discount'].sum():,.2f}"
    )

    c7.metric(
        "Average Delivery Time",
        f"{delivered['delivered_minutes'].mean():.1f} min"
        if delivered["delivered_minutes"].notna().any()
        else "N/A"
    )

    st.subheader("Orders by Status")
    st.bar_chart(df["status"].value_counts())

    st.subheader("Daily Order Trend")
    daily = (
        df.dropna(subset=["created_at"])
        .assign(date=lambda x: x["created_at"].dt.date)
        .groupby("date").size()
    )
    st.line_chart(daily)

# Page 2: City Performance
elif page == "City Performance":
    st.header("City Performance")

    city_summary = df.groupby("city").agg(
        Total_Orders=("order_id", "count"),
        Total_GMV=("gmv", "sum"),
        Average_Discount=("discount", "mean")
    )

    st.dataframe(city_summary, use_container_width=True)

    st.subheader("Orders by City")
    st.bar_chart(df["city"].value_counts())

    st.subheader("GMV by City")
    st.bar_chart(city_summary["Total_GMV"])

# Page 3: Discount Analysis
elif page == "Discount Analysis":
    st.header("Discount & Promotion Analysis")

    st.metric(
        "Total Discounts Given",
        f"₹{delivered['discount'].sum():,.2f}"
    )

    promo_orders = delivered[
        delivered["promo_code"].notna() &
        (delivered["promo_code"].astype(str).str.strip() != "")
    ]

    st.metric("Orders Using Promo Codes", f"{len(promo_orders):,}")

    st.subheader("Orders by Promo Code")
    if not promo_orders.empty:
        st.bar_chart(promo_orders["promo_code"].value_counts())
    else:
        st.info("No promotional orders in the selected data.")

    st.subheader("Discount Distribution")
    st.bar_chart(delivered["discount"].value_counts().sort_index())

# Page 4: Order Explorer
elif page == "Order Explorer":
    st.header("Order Explorer")

    st.write("Explore and filter individual order records.")

    search = st.text_input("Search by Order ID")

    result = df.copy()

    if search:
        result = result[
            result["order_id"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    st.write(f"Showing {len(result):,} orders")
    st.dataframe(result, use_container_width=True)

    st.download_button(
        "Download Filtered Data",
        data=result.to_csv(index=False).encode("utf-8"),
        file_name="zippto_filtered_orders.csv",
        mime="text/csv"
    )

st.divider()
st.caption("Zippto – Night Owl Analytics | Business Intelligence Dashboard")
