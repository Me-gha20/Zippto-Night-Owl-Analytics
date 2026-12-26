* \# ZIPTTO – Night Owl Business Analysis
* 
* \## 1. Project Overview
* 
* Zippto is a 10-minute grocery delivery platform operating midnight-to-4 AM delivery across four cities.
* 
* This project evaluates whether night delivery creates sustainable customer habits and business value or results in financial losses.
* 
* The analysis covers 16 weeks of order data and evaluates a free-delivery experiment conducted among randomly assigned customers.
* 
* \## 2. Objectives
* 
* \- Evaluate night versus day business performance.
* \- Analyze orders, GMV, refunds, and delivery performance.
* \- Calculate contribution margin and night operating costs.
* \- Measure customer conversion and repeat behavior.
* \- Evaluate the impact of free delivery.
* \- Provide data-driven business recommendations.
* 
* \## 3. Tools and Technologies
* 
* \- Python
* \- Pandas and NumPy
* \- Power BI
* \- Excel and CSV
* \- Jupyter Notebook / Python scripts
* 
* \## 4. Data Analysis Performed
* 
* \### Data Cleaning
* \- Identified and removed duplicate records.
* \- Validated city names and data consistency.
* \- Reviewed UTC and IST timestamps.
* \- Handled refunds and test orders.
* \- Prepared the cleaned dataset for analysis.
* 
* \### Business Analysis
* \- City-wise delivered orders and GMV.
* \- Daily and monthly order trends.
* \- Delivery time versus promised time.
* \- Refund analysis.
* \- Night and day performance comparison.
* \- Contribution margin analysis.
* 
* \### Customer and Experiment Analysis
* \- Customer conversion and repeat rates.
* \- Free-delivery versus control group comparison.
* \- Orders per assigned customer.
* \- Contribution per order.
* \- Statistical significance and novelty-effect analysis.
* 
* \## 5. Key Findings
* 
* | Metric | Result |
* |---|---:|
* | Night contribution margin after allocated store costs | -₹22.78 per order |
* | Day contribution margin | ₹97.17 per order |
* | Night customer repeat rate | 85.72% |
* | Increase in night orders per assigned customer with free delivery | 14.85% |
* | Free-delivery contribution per order | ₹37.26 |
* | Control contribution per order | ₹61.99 |
* 
* \*\*Experiment observation:\*\* The conversion difference was not statistically significant.
* 
* \## 6. Business Recommendation
* 
* Universal free delivery is not recommended based on the current financial results.
* 
* Recommended actions:
* \- Use targeted free-delivery offers.
* \- Monitor contribution margin and customer behavior.
* \- Improve night delivery operations.
* \- Focus on cities and operating periods with the largest losses.
* \- Continue monitoring experiment results before scaling the offer.
* 
* \## 7. Project Deliverables
* 
* \- Power BI interactive dashboard.
* \- Python data cleaning and analysis scripts.
* \- Cleaned dataset.
* \- Experiment analysis files.
* \- Business insights report.
* 
* \## 8. Repository Structure
* 
* ```text
* Zippto-Night-Owl-Analysis/
* │
* ├── raw/
* │   ├── orders.csv
* │   ├── customers.csv
* │   ├── stores.csv
* │   ├── riders.csv
* │   ├── experiment\_assignment.csv
* │   ├── cost\_rider\_by\_hour.csv
* │   └── cost\_sheet.json
* │
* ├── Python analysis scripts
* ├── Cleaned datasets
* ├── Experiment results
* ├── Final\_Business\_Insights.txt
* ├── M4\_Experiment\_Results.txt
* ├── Zippto\_Night\_Owl\_Dashboard.pbix
* └── README.md
* ```
* 
* \## 9. How to Run
* 
* 1\. Install Python 3.
* 2\. Install the required Python libraries used by the analysis scripts.
* 3\. Download or clone this repository.
* 4\. Open the project folder in VS Code or a terminal.
* 5\. Run the relevant Python scripts.
* 6\. Open the `.pbix` file using Power BI Desktop to explore the dashboard.
* 
* \## 10. Conclusion
* 
* This project demonstrates an end-to-end data analytics workflow, from raw data cleaning and exploratory analysis to financial evaluation, experiment analysis, dashboard development, and business recommendations.

