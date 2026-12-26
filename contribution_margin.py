
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
# ==========================================
# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv(BASE_DIR / "final_zippto_data.csv")
stores = pd.read_csv(RAW_DIR / "stores.csv")
rider = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as f:
    costs = json.load(f)

print("Files loaded successfully.")

# ==========================================
# 2. CHECK REQUIRED COLUMNS
# ==========================================

required_orders = [
    "order_id", "customer_id", "city", "created_at",
    "status", "gmv", "discount", "delivery_fee",
    "promised_minutes", "delivered_minutes", "is_test"
]

required_stores = ["city", "night_enabled"]
required_rider = ["hour", "rider_cost_per_order"]

for col in required_orders:
    if col not in df.columns:
        raise ValueError(f"Missing order column: {col}")

for col in required_stores:
    if col not in stores.columns:
        raise ValueError(f"Missing store column: {col}")

for col in required_rider:
    if col not in rider.columns:
        raise ValueError(f"Missing rider column: {col}")

# ==========================================
# 3. CLEAN DATA
# ==========================================

df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

df["status"] = df["status"].astype(str).str.strip().str.lower()

df["is_test"] = (
    df["is_test"].astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

df = df[
    (df["created_at"] >= "2026-09-28") &
    (df["is_test"] == False)
].copy()

# Keep analysis dates from all valid orders,
# not only delivered orders.
analysis_end = df["created_at"].max().date()
analysis_start = pd.Timestamp("2026-09-28").date()

nights = (analysis_end - analysis_start).days + 1

# ==========================================
# 4. FILTER DELIVERED ORDERS
# ==========================================

df["hour"] = df["created_at"].dt.hour

delivered = df[
    df["status"] == "delivered"
].copy()

delivered = delivered.dropna(
    subset=["created_at", "gmv", "discount", "delivery_fee"]
)

delivered["hour"] = delivered["created_at"].dt.hour

delivered["hour_band"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

print("\nDELIVERED ORDER CHECK")
print("Delivered orders:", len(delivered))

# ==========================================
# 5. CALCULATE NET REVENUE
# ==========================================

delivered["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

# ==========================================
# 6. MERGE RIDER COSTS SAFELY
# ==========================================

rider["hour"] = pd.to_numeric(rider["hour"], errors="raise")

if rider["hour"].duplicated().any():
    raise ValueError("Duplicate hours found in rider cost file.")

# Remove an existing rider-cost column before merging.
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

missing_rider = delivered["rider_cost_per_order"].isna().sum()

print("\nRIDER COST VALIDATION")
print("Missing rider costs:", missing_rider)
print("Orders after merge:", len(delivered))

if missing_rider > 0:
    raise ValueError("Some orders do not have rider costs.")

# ==========================================
# 7. CONTRIBUTION BEFORE STORE COST
# ==========================================

delivered["contribution_before_store"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# ==========================================
# 8. NIGHT STORE COST
# ==========================================

stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

night_stores = stores[
    stores["night_enabled"]
].copy()

total_night_stores = len(night_stores)

total_store_cost = (
    total_night_stores
    * nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

night = delivered[
    delivered["hour_band"] == "Night"
].copy()

day = delivered[
    delivered["hour_band"] == "Day"
].copy()

if len(night) == 0 or len(day) == 0:
    raise ValueError("Night or day delivered orders are missing.")

night_margin = (
    night["contribution_before_store"].sum()
    - total_store_cost
) / len(night)

day_margin = day["contribution_before_store"].mean()

# ==========================================
# 9. FINAL CONTRIBUTION MARGIN
# ==========================================

print("\n" + "=" * 45)
print("FINAL CONTRIBUTION MARGIN")
print("=" * 45)

print(f"Night margin per order: Rs. {night_margin:.2f}")
print(f"Day margin per order: Rs. {day_margin:.2f}")

print("Night orders:", len(night))
print("Day orders:", len(day))

print("Night-enabled stores:", total_night_stores)
print("Analysis nights:", nights)
print("Analysis start:", analysis_start)
print("Analysis end:", analysis_end)
print(f"Total store cost: Rs. {total_store_cost:.2f}")

# ==========================================
# 10. NIGHT CONTRIBUTION MARGIN BY CITY
# ==========================================

city_store_counts = (
    night_stores.groupby("city").size()
)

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
        "orders": len(group),
        "contribution_before_store": round(
            group["contribution_before_store"].sum(), 2
        ),
        "night_stores": store_count,
        "store_cost": round(city_store_cost, 2),
        "margin_per_order": round(city_margin, 2)
    })

city_results = pd.DataFrame(city_results)

print("\nNIGHT CONTRIBUTION MARGIN BY CITY")
print(city_results.to_string(index=False))

# ==========================================
# 11. NIGHT REPEAT RATE
# ==========================================

customer_orders = (
    night.groupby("customer_id")["order_id"].nunique()
)

night_customers = len(customer_orders)

repeat_customers = (
    customer_orders >= 2
).sum()

repeat_rate = (
    repeat_customers / night_customers * 100
    if night_customers else 0
)

print("\nNIGHT REPEAT RATE")
print("Night customers:", night_customers)
print("Repeat customers:", repeat_customers)
print(f"Repeat rate: {repeat_rate:.2f}%")

# ==========================================
# 12. REFUND RATE
# ==========================================

refunds = df[
    df["status"].str.contains("refund", na=False)
].copy()

refunds["hour"] = refunds["created_at"].dt.hour

refunds["hour_band"] = refunds["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

delivered_gmv = delivered.groupby("hour_band")["gmv"].sum()

refund_gmv = refunds.groupby("hour_band")["gmv"].sum()

print("\nREFUND RATE")

for band in ["Night", "Day"]:
    base_gmv = delivered_gmv.get(band, 0)
    refund_value = abs(refund_gmv.get(band, 0))

    rate = (
        refund_value / base_gmv * 100
        if base_gmv else 0
    )

    print(f"{band} refund rate: {rate:.2f}%")

# ==========================================
# 13. ON-TIME DELIVERY
# ==========================================

print("\nON-TIME DELIVERY")

for band, group in delivered.groupby("hour_band"):

    valid_times = group.dropna(
        subset=["promised_minutes", "delivered_minutes"]
    )

    on_time = (
        valid_times["delivered_minutes"]
        <= valid_times["promised_minutes"]
    )

    percentage = (
        on_time.mean() * 100
        if len(valid_times) else 0
    )

    print(f"{band} on-time delivery: {percentage:.2f}%")

# ==========================================
# 14. AVERAGE ORDER VALUE
# ==========================================

print("\nAVERAGE ORDER VALUE")

night_aov = night["gmv"].mean()
day_aov = day["gmv"].mean()

print(f"Night AOV: Rs. {night_aov:.2f}")
print(f"Day AOV: Rs. {day_aov:.2f}")

print("\nCONTRIBUTION ANALYSIS COMPLETED.")
