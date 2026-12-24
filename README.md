# Uber Analytics | End-to-End Data Analysis

**Python · SQL (SQLite) · Power BI · DAX · Excel**

An end-to-end ride-hailing analytics project exploring **450,000 booking requests** from January 2024 to December 2025. The analysis evaluates booking performance, vehicle demand, revenue growth, rider behaviour and operational opportunities.

![Uber Analytics homepage](dashbord/1_Home.webp)

## Business Problem

Identify opportunities to improve ride completion, increase booking revenue, allocate vehicles effectively and enhance customer experience.

## Dataset & Methodology

The dataset is a synthetic expansion of an Excel-based ride-hailing dataset, covering 24 months, seven original vehicle types and 176 location names. It contains six related tables: bookings, customers, vehicles, locations, ride details and ride exceptions.

- **Python (Pandas, NumPy):** generated and cleaned data, removed duplicates, standardized dates and categories, handled invalid values, validated keys and created a consolidated master table.
- **EDA (Matplotlib, Seaborn):** explored booking patterns, revenue trends, vehicle performance and customer behaviour.
- **SQL (SQLite):** answered 30 stakeholder questions using joins, aggregations, CASE expressions, CTEs and window functions.
- **Power BI & DAX:** developed five interactive report pages with year filters, monthly and quarterly comparisons, vehicle performance trends and financial KPIs.

## Key Performance Indicators

| Metric | 2024 | 2025 | Change |
| --- | ---: | ---: | ---: |
| Booking requests | 180,000 | 270,000 | +50.00% |
| Completed rides | 104,400 | 194,399 | +86.21% |
| Completion rate | 58.00% | 72.00% | +14 pp |
| Total recorded booking value | ₹5.92 Cr | ₹11.17 Cr | +88.70% |
| Completed booking value | ₹5.31 Cr | ₹10.54 Cr | +98.55% |
| Lost bookings | 75,600 | 75,601 | Essentially flat |

*The dashboard's Revenue KPI uses recorded booking value, including incomplete rides. Completed booking value excludes incomplete and cancelled rides. Both are gross booking-value measures, not company net revenue.*

## Key Findings & Business Recommendations

| Finding | Recommendation |
| --- | --- |
| Booking volume grew 50%, while the completion rate improved from 58% to 72%. However, approximately 75,600 requests remained unsuccessful in each year. | Monitor both the loss rate and absolute lost bookings; investigate cancellation reasons and availability gaps. |
| Total recorded booking value reached ₹11.17 Cr in 2025, up 88.70% YoY. Q4 was the strongest quarter in the dashboard. | Plan capacity for higher-demand periods and monitor month-over-month performance. |
| Bike and Auto together represented about 49.4% of 2025 bookings and 48.4% of booking value, based on the dashboard's vehicle grouping. | Prioritize service availability in high-volume vehicle categories and monitor completion rates by type. |
| The 2025 dashboard identifies Khandsa as the busiest pickup area, 6 PM as the peak hour and a 5.10% no-driver-found rate. | Investigate dispatch coverage and test targeted driver allocation around peak periods and demand hotspots. |
| About 88.3K unique riders requested bookings in 2025. UPI led recorded payment activity. | Track repeat usage and maintain reliable digital checkout; evaluate rider engagement initiatives. |

## Power BI Dashboard

### Overview
Booking status, completed and lost rides, monthly and quarterly trends, distance, top locations and ratings.

![Overview dashboard](Images/uber-overview.webp)

### Vehicle Analytics
Vehicle-wise bookings, customer counts, booking value and monthly completed-ride trends.

![Vehicle analytics dashboard](Images/uber-vehicles.webp)

### Revenue Analytics
Year-over-year monthly booking-value comparison, payment-method mix, average fare indicators and top revenue-generating riders.

![Revenue analytics dashboard](Images/uber-revenue.webp)

### Rider Analytics
Customer trends, vehicle preferences, payment activity and demand indicators.

![Rider analytics dashboard](Images/uber-rider.webp)

## Project Structure

```text
Uber-Analytics/
├── dashboard/         # Power BI report
├── data/
│   ├── raw/           # Six source tables with simulated messy data
│   ├── cleaned/       # Cleaned relational tables
│   └── master/        # Dashboard-ready consolidated dataset
├── Images/            # Power BI dashboard screenshots
├── memo-/             # Business questions, data dictionary, audits and growth summaries
├── notebooks/         # Data generation, cleaning and EDA scripts/notebooks
├── sql/               # Business queries, execution script and query results
├── .gitignore
├── requirements.txt
└── README.md
```

## How to Run

```bash
git clone https://github.com/ChinmayNarayan27/Uber-Analytics.git
cd Uber-Analytics
pip install -r requirements.txt
```

Open the EDA notebook to explore the included master dataset. The SQL questions are in `sql/business_queries.sql`. Open the report in Power BI Desktop and update its data source paths to the local dataset if required.

## Limitations

- The dataset was generated for portfolio analysis; growth, seasonality and business outcomes were intentionally simulated. Findings are illustrative and do not represent actual Uber performance.
- Booking values and distances are treated as INR and kilometers. Driver payouts, operating costs and refunds are unavailable, so profitability cannot be calculated.
- Customer activity is limited to the observed period. Payment information and distance can be missing for unsuccessful bookings.

## Author

**Chinmay Narayan** · [GitHub](https://github.com/ChinmayNarayan27)
