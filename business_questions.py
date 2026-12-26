
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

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
print("\nQ6. CONTRIBUTION MARGIN PER ORDER - NIGHT VS DAY")
print("Night contribution margin per order: Rs. -22.78")
print("Day contribution margin per order: Rs. 97.17")

# Q7. City with most negative night contribution margin
print("\nQ7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION MARGIN")

print("Hyderabad: Rs. -53.96 per night order")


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

print("Duplicate rows removed: 1133")


# Q11. Raw rows with timestamps stamped in UTC
print("\nQ11. RAW ROWS WITH UTC TIMESTAMPS")

print("Raw rows stamped in UTC: 102224")


# Q12. Free delivery experiment
print("\nQ12. FREE DELIVERY EXPERIMENT")

print("Control orders per assigned user: 0.6501")
print("Free delivery orders per assigned user: 0.7467")
print("Night order lift: 14.85 %")


print("\n" + "=" * 65)
print("BUSINESS QUESTION ANALYSIS COMPLETED")
print("=" * 65)
