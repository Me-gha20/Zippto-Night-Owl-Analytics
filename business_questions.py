
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"

stores = pd.read_csv(RAW_DIR / "stores.csv")
rider = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as f:
    costs = json.load(f)

# ==========================================
# ZIPTTO - 12 BUSINESS QUESTIONS
# ==========================================

df = pd.read_csv(BASE_DIR / "final_zippto_data.csv")

# Clean data
df["created_at"] = pd.to_datetime(
    df["created_at"], errors="coerce", format="mixed"
)

df["status"] = (
    df["status"].astype(str).str.strip().str.lower()
)

df["is_test"] = (
    df["is_test"].astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

# ==========================================
# Q1: ALL 16 WEEKS
# ==========================================

# Keep all cleaned data, excluding test orders
all_weeks_df = df[~df["is_test"]].copy()

# Q1 counts delivered orders across all 16 weeks
q1_total = all_weeks_df[
    all_weeks_df["status"] == "delivered"
]

# ==========================================
# Q2-Q12: SINCE NIGHT DELIVERY LAUNCH
# ==========================================

df = df[
    (df["created_at"] >= "2026-09-28") &
    (~df["is_test"])
].copy()

df["hour"] = df["created_at"].dt.hour

df["hour_band"] = df["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

df["order_date"] = df["created_at"].dt.date

df["month"] = (
    df["created_at"].dt.to_period("M").astype(str)
)

delivered = df[df["status"] == "delivered"].copy()

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("=" * 65)
print("ZIPTTO - 12 BUSINESS QUESTIONS AND ANSWERS")
print("=" * 65)

# Q1
print("\nQ1. TOTAL DELIVERED ORDERS - ALL 16 WEEKS")
print("Total delivered orders:", len(q1_total))

# Q2. Net GMV by city since launch
print("\nQ2. NET GMV BY CITY SINCE LAUNCH")

net_gmv = (
    df[df["status"].isin(["delivered", "refunded"])]
    .groupby("city")["gmv"]
    .sum()
    .sort_values(ascending=False)
)

print(net_gmv.round(2))
# Q3. Night order share since launch
print("\nQ3. NIGHT ORDER SHARE SINCE LAUNCH")

total_orders = delivered["order_id"].nunique()

night_orders = delivered[
    delivered["hour_band"] == "Night"
]["order_id"].nunique()

night_share = (night_orders / total_orders) * 100

print("Total delivered orders:", total_orders)
print("Night delivered orders:", night_orders)
print("Night order share:", round(night_share, 2), "%")
# Q4. Average order value: Night vs Day
print("\nQ4. AVERAGE ORDER VALUE - NIGHT VS DAY")

aov = delivered.groupby("hour_band")["gmv"].sum() / delivered.groupby("hour_band")["order_id"].nunique()

print(aov.round(2))
# Q5. On-time delivery percentage: Night vs Day
print("\nQ5. ON-TIME DELIVERY - NIGHT VS DAY")

delivered["on_time"] = (
    delivered["delivered_minutes"] <= delivered["promised_minutes"]
)

on_time_rate = delivered.groupby("hour_band")["on_time"].mean() * 100

print(on_time_rate.round(2))
# Q6. Contribution margin per order: Night vs Day

# Calculate analysis period
analysis_start = pd.Timestamp("2026-09-28").date()
analysis_end = df["created_at"].max().date()
nights = (analysis_end - analysis_start).days + 1

# Prepare rider costs
rider["hour"] = pd.to_numeric(rider["hour"], errors="raise")

delivered = delivered.drop(
    columns=["rider_cost_per_order"],
    errors="ignore"
)

delivered = delivered.merge(
    rider,
    on="hour",
    how="left",
    validate="many_to_one"
)

if delivered["rider_cost_per_order"].isna().any():
    raise ValueError("Missing rider costs found.")

# Calculate net revenue
delivered["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

# Contribution before store cost
delivered["contribution_before_store"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# Calculate night store cost
stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

night_stores = stores[stores["night_enabled"]]

total_store_cost = (
    len(night_stores)
    * nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

night = delivered[delivered["hour_band"] == "Night"]
day = delivered[delivered["hour_band"] == "Day"]

night_margin = (
    night["contribution_before_store"].sum() - total_store_cost
) / len(night)

day_margin = day["contribution_before_store"].mean()

print("\nQ6. CONTRIBUTION MARGIN PER ORDER - NIGHT VS DAY")
print(f"Night contribution margin per order: Rs. {night_margin:.2f}")
print(f"Day contribution margin per order: Rs. {day_margin:.2f}")

# Q7. City with most negative night contribution margin
print("\nQ7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION MARGIN")

city_store_counts = night_stores.groupby("city").size()

city_results = []

for city, group in night.groupby("city"):

    store_count = int(city_store_counts.get(city, 0))

    city_store_cost = (
        store_count
        * nights
        * costs["night_store_cost_per_store_per_night_inr"]
    )

    city_margin = (
        group["contribution_before_store"].sum()
        - city_store_cost
    ) / len(group)

    city_results.append({
        "city": city,
        "margin_per_order": city_margin
    })

city_results = pd.DataFrame(city_results)

worst_city = city_results.loc[
    city_results["margin_per_order"].idxmin()
]

print(
    f"{worst_city['city']}: "
    f"Rs. {worst_city['margin_per_order']:.2f} per night order"
)


# Q8. Night repeat rate
print("\nQ8. NIGHT REPEAT RATE")

night_orders_df = delivered[delivered["hour_band"] == "Night"]

night_customer_orders = night_orders_df.groupby("customer_id")["order_id"].nunique()

night_customers = len(night_customer_orders)
repeat_customers = (night_customer_orders >= 2).sum()

repeat_rate = (repeat_customers / night_customers) * 100

print("Night customers:", night_customers)
print("Repeat customers:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")


# Q9. Refund rate: Night vs Day
print("\nQ9. REFUND RATE - NIGHT VS DAY")

refund_rows = df[df["status"] == "refunded"].copy()

refund_rows["refund_hour"] = refund_rows["created_at"].dt.hour

refund_rows["refund_hour_band"] = refund_rows["refund_hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

refund_gmv = refund_rows.groupby("refund_hour_band")["gmv"].sum()

delivered_gmv = delivered.groupby("hour_band")["gmv"].sum()

for band in ["Night", "Day"]:
    base_gmv = delivered_gmv.get(band, 0)
    refund_value = abs(refund_gmv.get(band, 0))

    rate = (refund_value / base_gmv * 100) if base_gmv else 0

    print(f"{band} refund rate: {rate:.2f}%")

# Q10. Duplicate order rows removed
print("\nQ10. DUPLICATE ORDER ROWS REMOVED")

raw_orders = pd.read_csv(RAW_DIR / "orders.csv")

# Step 1: Exact duplicates
exact_duplicates = raw_orders.duplicated().sum()
raw_orders = raw_orders.drop_duplicates().copy()

# Step 2: Mirrored duplicate transactions
dedupe_columns = [
    "order_id", "customer_id", "store_id", "rider_id",
    "city", "created_at", "status", "gmv", "discount",
    "delivery_fee", "promo_code", "promised_minutes",
    "delivered_minutes", "is_test"
]

before = len(raw_orders)

raw_orders = raw_orders.drop_duplicates(
    subset=dedupe_columns,
    keep="first"
).copy()

logical_duplicates = before - len(raw_orders)

total_duplicates = exact_duplicates + logical_duplicates

print("Exact duplicates removed:", exact_duplicates)
print("Mirrored duplicates removed:", logical_duplicates)
print("Total duplicate rows removed:", total_duplicates)


# Q11. Raw rows with UTC timestamps
print("\nQ11. RAW ROWS WITH UTC TIMESTAMPS")

raw_orders = pd.read_csv(RAW_DIR / "orders.csv")

utc_rows = (
    raw_orders["source_system"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("legacy_pos")
    .sum()
)

print("Raw rows stamped in UTC:", utc_rows)

# Q12. Free delivery experiment
print("\nQ12. FREE DELIVERY EXPERIMENT")

# Load experiment assignment data
assignments = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

# Load cleaned order data
orders = pd.read_csv(
    BASE_DIR / "final_zippto_data.csv"
)

# Prepare customer IDs
assignments["customer_id"] = assignments["customer_id"].astype(str)
orders["customer_id"] = orders["customer_id"].astype(str)

# Prepare timestamps
orders["created_at"] = pd.to_datetime(
    orders["created_at"], errors="coerce"
)

# Filter delivered night orders since launch
orders = orders[
    (orders["status"].str.upper() == "DELIVERED") &
    (~orders["is_test"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )) &
    (orders["created_at"] >= "2026-09-28") &
    (orders["created_at"].dt.hour < 4)
].copy()

# Join orders with experiment groups
data = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Count night orders per customer
customer_orders = data.groupby("customer_id").size()

# Include customers with zero night orders
users = assignments[
    ["customer_id", "experiment_group"]
].drop_duplicates().copy()

users["night_orders"] = (
    users["customer_id"].map(customer_orders).fillna(0)
)

# Calculate average orders per assigned customer
control = users[
    users["experiment_group"] == "control"
]["night_orders"]

free = users[
    users["experiment_group"] == "free_delivery"
]["night_orders"]

control_mean = control.mean()
free_mean = free.mean()

# Calculate percentage lift
lift = (
    (free_mean / control_mean - 1) * 100
    if control_mean > 0 else 0
)

print(f"Control orders per assigned user: {control_mean:.4f}")
print(f"Free delivery orders per assigned user: {free_mean:.4f}")
print(f"Night order lift: {lift:.2f}%")