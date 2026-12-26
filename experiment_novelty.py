
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent / "Final_Submission"
RAW_DIR = BASE_DIR / "raw"

print("ZIPTTO - NOVELTY EFFECT ANALYSIS")
print("=" * 55)

# 1. Load datasets
orders = pd.read_csv(BASE_DIR / "final_zippto_data.csv")
assignments = pd.read_csv(RAW_DIR / "experiment_assignment.csv")

# 2. Prepare customer IDs
orders["customer_id"] = orders["customer_id"].astype(str)
assignments["customer_id"] = assignments["customer_id"].astype(str)

# 3. Convert timestamp
orders["created_at"] = pd.to_datetime(
    orders["created_at"], errors="coerce"
)

# 4. Filter valid delivered orders since launch
orders["is_test"] = (
    orders["is_test"].astype(str).str.lower()
    .isin(["true", "1", "yes"])
)

orders = orders[
    (orders["status"].str.upper() == "DELIVERED") &
    (~orders["is_test"]) &
    (orders["created_at"] >= "2026-09-28") &
    (orders["created_at"].dt.hour < 4)
].copy()

# 5. Merge experiment assignment
orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# 6. Create week number since launch
orders["week_number"] = (
    (orders["created_at"] - pd.Timestamp("2026-09-28"))
    .dt.days // 7 + 1
)

# 7. Weekly experiment results
weekly = orders.groupby(
    ["week_number", "experiment_group"]
).agg(
    total_orders=("order_id", "count"),
    active_customers=("customer_id", "nunique"),
    total_gmv=("gmv", "sum")
).reset_index()

# 8. Count assigned customers in each group
assigned_users = assignments.groupby(
    "experiment_group"
)["customer_id"].nunique()

# 9. Compare weekly order counts
comparison = weekly.pivot(
    index="week_number",
    columns="experiment_group",
    values="total_orders"
).fillna(0)

# 10. Calculate orders per assigned customer
for group in ["control", "free_delivery"]:
    if group in comparison.columns:
        comparison[group + "_orders_per_user"] = (
            comparison[group] / assigned_users[group]
        )

# 11. Calculate weekly order lift
if "control" in comparison.columns and "free_delivery" in comparison.columns:
    comparison["order_lift_percent"] = (
        (
            comparison["free_delivery_orders_per_user"] -
            comparison["control_orders_per_user"]
        ) /
        comparison["control_orders_per_user"].replace(0, pd.NA)
    ) * 100

# 12. Display results
print("\nWEEKLY EXPERIMENT RESULTS")
print("=" * 55)
print(weekly.to_string(index=False))

print("\nWEEKLY ORDER COMPARISON")
print("=" * 55)
print(comparison.to_string())

# 13. Save results
weekly.to_csv(
    BASE_DIR / "novelty_effect_results.csv",
    index=False
)

comparison.to_csv(
    BASE_DIR / "novelty_effect_comparison.csv"
)

print("\nAnalysis completed successfully!")
print("Results saved inside Final_Submission:")
print("1. novelty_effect_results.csv")
print("2. novelty_effect_comparison.csv")
