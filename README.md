# ZIPTTO – Night Owl Business Analysis

## 1. Project Overview

Zippto is a 10-minute grocery delivery platform operating midnight-to-4 AM delivery across four cities.

This project evaluates whether night delivery creates sustainable customer habits and business value or results in financial losses.

The analysis covers 16 weeks of order data and evaluates a free-delivery experiment conducted among randomly assigned customers.

## 2. Objectives

- Evaluate night versus day business performance.
- Analyze orders, GMV, refunds, and delivery performance.
- Calculate contribution margin and night operating costs.
- Measure customer conversion and repeat behavior.
- Evaluate the impact of free delivery.
- Provide data-driven business recommendations.

## 3. Tools and Technologies

- Python
- Pandas
- SciPy
- Power BI
- Excel and CSV
- VS Code

## 4. Data Analysis Performed

### Data Cleaning
- Identified and removed duplicate records.
- Validated city names and data consistency.
- Reviewed UTC and IST timestamps.
- Handled refunds and test orders.
- Prepared the cleaned dataset for analysis.

### Business Analysis
- City-wise delivered orders and GMV.
- Daily and monthly order trends.
- Delivery time versus promised time.
- Refund analysis.
- Night and day performance comparison.
- Contribution margin analysis.

### Customer and Experiment Analysis
- Customer conversion and repeat rates.
- Free-delivery versus control group comparison.
- Orders per assigned customer.
- Contribution per order.
- Statistical significance and novelty-effect analysis.

## 5. Key Findings

| Metric | Result |
|---|---:|
| Night contribution margin after allocated store costs | -₹22.78 per order |
| Day contribution margin | ₹97.17 per order |
| Night customer repeat rate | 85.72% |
| Increase in night orders per assigned customer with free delivery | 14.85% |
| Free-delivery contribution per order | ₹37.26 |
| Control contribution per order | ₹61.99 |

**Experiment observation:** The conversion difference was not statistically significant.

## 6. Business Recommendation

Universal free delivery is not recommended based on the current financial results.

Recommended actions:
- Use targeted free-delivery offers.
- Monitor contribution margin and customer behavior.
- Improve night delivery operations.
- Focus on cities and operating periods with the largest losses.
- Continue monitoring experiment results before scaling the offer.

## 7. Project Deliverables

- Power BI interactive dashboard.
- Python data cleaning and analysis scripts.
- Cleaned dataset.
- Experiment analysis files.
- Business insights report.

## 8. Repository Structure

```text
Zippto-Night-Owl-Analytics/
│
├── raw/
│   ├── orders.csv
│   ├── customers.csv
│   ├── stores.csv
│   ├── riders.csv
│   ├── experiment_assignment.csv
│   ├── cost_rider_by_hour.csv
│   ├── cost_sheet.json
│   ├── questions.md
│   └── README.md
│
├── business_questions.py
├── contribution_margin.py
├── experiment_financial.py
├── experiment_novelty.py
├── experiment_significance.py
├── final_zippto_data.csv
├── experiment_results.txt
├── Final_Business_Insights.txt
├── M4_Experiment_Results.txt
├── Zippto_Night_Owl_Dashboard.pbix
├── requirements.txt
└── README.md
```

## 9. How to Run

1. Install Python 3.
2. Clone or download this repository.
3. Open the project folder in VS Code.
4. Install the required libraries:

```bash
pip install -r requirements.txt
```

5. Run the relevant Python analysis scripts.
6. Open `Zippto_Night_Owl_Dashboard.pbix` using Power BI Desktop.

## 10. Conclusion

This project demonstrates an end-to-end data analytics workflow, from raw data cleaning and exploratory analysis to financial evaluation, experiment analysis, dashboard development, and business recommendations.
---


---

## Power BI Dashboard

### 1. Zippto Night Owl – Main Dashboard
![Main Dashboard](<Zippto Night Owl Dashboard.png.png>)

### 2. Experiment Analysis
![Experiment Analysis](<Free-delivery experiment results.png.png>)

### 3. Key Performance Indicators
![5 KPI Cards](<5 KPI cards.png.png>)

### 4. Visual Analysis Charts
![Visual Analysis Charts](<Visual analysis charts.png.png>)
