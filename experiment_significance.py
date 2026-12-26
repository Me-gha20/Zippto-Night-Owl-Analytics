
import pandas as pd
from scipy.stats import ttest_ind, t
from math import sqrt, erf
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"

# Load datasets
orders = pd.read_csv(BASE_DIR / "final_zippto_data.csv")
assignments = pd.read_csv(RAW_DIR / "experiment_assignment.csv")

# Prepare assignments
assignments["customer_id"] = assignments["customer_id"].astype(str)

# Prepare orders
orders["customer_id"] = orders["customer_id"].astype(str)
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

# Join experiment groups
data = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Count night orders per customer
customer_orders = (
    data.groupby("customer_id")
    .size()
    .rename("night_orders")
)

users = assignments[
    ["customer_id", "experiment_group"]
].drop_duplicates().copy()

users["night_orders"] = (
    users["customer_id"].map(customer_orders).fillna(0)
)

control = users[
    users["experiment_group"] == "control"
]["night_orders"]

free = users[
    users["experiment_group"] == "free_delivery"
]["night_orders"]

# Night orders per assigned customer
test = ttest_ind(free, control, equal_var=False)

control_mean = control.mean()
free_mean = free.mean()

lift = (
    (free_mean / control_mean - 1) * 100
    if control_mean else 0
)

# 95% confidence interval for order difference
difference = free_mean - control_mean

se_diff = sqrt(
    free.var(ddof=1) / len(free) +
    control.var(ddof=1) / len(control)
)

df_num = (
    free.var(ddof=1) / len(free) +
    control.var(ddof=1) / len(control)
) ** 2

df_den = (
    (free.var(ddof=1) / len(free)) ** 2 / (len(free) - 1) +
    (control.var(ddof=1) / len(control)) ** 2 / (len(control) - 1)
)

welch_df = df_num / df_den
critical_t = t.ppf(0.975, welch_df)

order_ci_low = difference - critical_t * se_diff
order_ci_high = difference + critical_t * se_diff

# Approximate 95% confidence interval for percentage lift
if control_mean > 0:
    lift_se = sqrt(
        free.var(ddof=1) / (len(free) * control_mean**2) +
        (free_mean**2 * control.var(ddof=1)) /
        (len(control) * control_mean**4)
    )
    lift_ci_low = (
        free_mean / control_mean - 1 - 1.96 * lift_se
    ) * 100
    lift_ci_high = (
        free_mean / control_mean - 1 + 1.96 * lift_se
    ) * 100
else:
    lift_ci_low = 0
    lift_ci_high = 0

# Active customer conversion
control_active = (control > 0).sum()
free_active = (free > 0).sum()

n1 = len(control)
n2 = len(free)

p1 = control_active / n1
p2 = free_active / n2

pooled = (control_active + free_active) / (n1 + n2)

standard_error = sqrt(
    pooled * (1 - pooled) * (1/n1 + 1/n2)
)

z_score = (p2 - p1) / standard_error if standard_error else 0
p_value_conversion = 1 - erf(abs(z_score) / sqrt(2))

# 95% confidence interval for conversion difference
conversion_difference = p2 - p1

conversion_se = sqrt(
    (p1 * (1 - p1) / n1) +
    (p2 * (1 - p2) / n2)
)

conversion_ci_low = (
    conversion_difference - 1.96 * conversion_se
) * 100

conversion_ci_high = (
    conversion_difference + 1.96 * conversion_se
) * 100

# Display results
print("\nZIPTTO EXPERIMENT SIGNIFICANCE TEST")
print("=" * 55)

print("\nNIGHT ORDERS PER ASSIGNED CUSTOMER")
print(f"Control average: {control_mean:.4f}")
print(f"Free delivery average: {free_mean:.4f}")
print(f"Order lift: {lift:.2f}%")
print(f"Welch t-test p-value: {test.pvalue:.6f}")

print(
    f"95% CI for order difference: "
    f"{order_ci_low:.4f} to {order_ci_high:.4f}"
)
print(
    f"Approx. 95% CI for order lift: "
    f"{lift_ci_low:.2f}% to {lift_ci_high:.2f}%"
)

print("\nACTIVE CUSTOMER CONVERSION")
print(f"Control: {p1 * 100:.2f}%")
print(f"Free delivery: {p2 * 100:.2f}%")
print(
    f"Conversion difference: "
    f"{conversion_difference * 100:.2f} percentage points"
)
print(f"Conversion p-value: {p_value_conversion:.6f}")
print(
    f"95% CI for conversion difference: "
    f"{conversion_ci_low:.2f} to {conversion_ci_high:.2f} "
    f"percentage points"
)

print("\nINTERPRETATION")
if test.pvalue < 0.05:
    print("Order difference is statistically significant.")
else:
    print("Order difference is NOT statistically significant.")

if p_value_conversion < 0.05:
    print("Conversion difference is statistically significant.")
else:
    print("Conversion difference is NOT statistically significant.")
