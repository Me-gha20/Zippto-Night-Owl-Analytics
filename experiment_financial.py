
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"

print("ZIPTTO - EXPERIMENT FINANCIAL COMPARISON")
print("=" * 50)

# Load datasets
orders = pd.read_csv(BASE_DIR / "final_zippto_data.csv")
assignments = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

# Convert timestamps
orders["created_at"] = pd.to_datetime(
    orders["created_at"], errors="coerce"
)

# Filter delivered, non-test orders since launch
orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= "2026-09-28") &
    (~orders["is_test"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    ))
].copy()

# Identify night orders
orders["hour"] = orders["created_at"].dt.hour
night = orders[
    orders["hour"].isin([0, 1, 2, 3])
].copy()

# Add rider costs and experiment groups
night = night.merge(rider_costs, on="hour", how="left")
night = night.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)
night.to_csv(BASE_DIR / "experiment_orders_for_powerbi.csv", index=False)
print("Power BI experiment data exported successfully!")

# Calculate contribution before shared store costs
night["contribution_before_store_cost"] = (
    0.22 * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
    - night["rider_cost_per_order"]
    - 7.0
)

# Calculate results by experiment group
results = night.groupby("experiment_group").agg(
    night_orders=("order_id", "count"),
    total_contribution=("contribution_before_store_cost", "sum"),
    margin_per_order=("contribution_before_store_cost", "mean")
)

# Include every assigned customer
user_counts = assignments.groupby(
    "experiment_group"
)["customer_id"].nunique()

results["assigned_users"] = user_counts

results["margin_per_assigned_user"] = (
    results["total_contribution"] / results["assigned_users"]
)

print("\nFINANCIAL RESULTS BEFORE SHARED STORE COST")
print(results.round(2).to_string())

print("\nTOTAL NIGHT ORDERS:", len(night))
print("\nANALYSIS COMPLETED")
