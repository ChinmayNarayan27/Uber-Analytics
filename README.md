# Uber Ride Analytics | 2024–2025

## The question
How can a ride-hailing business improve booking completion, understand revenue drivers, reduce cancellations and identify fleet deployment opportunities? This portfolio project extends the supplied Uber Power BI workbook and business requirements into an end-to-end analytics workflow for operations, finance, fleet, customer experience and location strategy teams.

## The data
The supplied workbook's Sheet1 has 150,000 rows and 19 columns. The other two sheets contain image links, not transactions, and are excluded. The project uses 450,000 **synthetic bookings** (exactly 3× the source row count) dated January 1, 2024 through December 31, 2025. Whole source rows were sampled with replacement, new unique booking identifiers assigned, and dates redistributed across the period with a fixed random seed (42). Customer identifiers and categorical patterns originate from the source. Dates are simulated, not historical Uber activity. Source booking IDs are not reliable unique keys (148,767 distinct IDs); new IDs avoid that issue.

| Table | Grain | Raw rows | Clean rows |
|---|---|---:|---:|
| bookings | One booking request | 452,250 | 450,000 |
| ride_details | One booking with recorded ride value | 306,848 | 305,948 |
| ride_exceptions | One booking with exception reason | 140,015 | 139,565 |
| customers | One customer | 100,003 | 100,003 |
| vehicles | One vehicle category | 7 | 7 |
| locations | One location | 176 | 176 |
| uber_master | One booking, all statuses | — | 450,000 |

## My approach
1. Inspect the original schema and separate the booking fact from ride outcomes, exceptions and lookup tables.
2. Create synthetic booking records, introduce a small number of controlled data quality issues, and export raw CSVs.
3. Use Pandas to remove exact duplicates, trim whitespace, normalize categories, parse mixed dates and replace invalid numeric measurements with nulls. Do not invent missing measurements or fill structural nulls with zero.
4. Validate primary keys, foreign keys, dates and merge cardinality. Left join optional outcomes and exceptions so failed bookings are retained. Create the master table with date dimensions and status flags.
5. Execute 30 SQL queries grouped by stakeholder; save actual results. Design a Power BI reporting layer using the master table or related clean tables (not both as active competing facts).

## What I found
| KPI | Result |
|---|---:|
| Total requests | 450,000 |
| Completed bookings | 279,022 |
| Lost bookings (all non-completed) | 170,978 |
| Completion rate | 62.00% |
| Completed booking value (assumed INR) | ₹141,654,290 |
| Average completed fare | ₹507.68 |
| Recorded completed distance (assumed km) | 7,247,649.05 |
| Average driver rating (valid completed measurements) | 4.23 / 5 |

- Driver cancellations account for 81,323 requests, the largest non-completed status; investigate the source reason categories before proposing interventions (Q02, Q18).
- Auto generates ₹35.02 million of completed value, 24.73% of total, followed by Go Mini (Q07).
- UPI accounts for 125,498 completed rides and ₹63.76 million of completed value (Q12).
- 18:00 is the busiest hour, with 37,302 booking requests (Q05).
- Old Gurgaon records 246 no-driver-found incidents, or 10.09% of local requests (Q26).
- Of customers with a completed ride, 7,061 have exactly one, 31,596 have two to four, and 23,532 have five or more in this observation window (Q21).

## What this means to Uber (illustrative recommendations)
Prioritize driver cancellation investigation and trial dispatch coverage around high-demand hours and high no-driver-rate areas. Monitor completion rate and loss rate alongside demand rather than optimizing raw booking volume. Explore Auto availability and UPI checkout reliability given their shares. Use observed repeat-ride groups for customer research, not as proof of lifetime loyalty. Validate these hypotheses with genuine operational data before implementing changes.

## Limitations
- Synthetic/resampled dataset from a tutorial; findings do not describe real Uber performance. Randomized dates erase genuine seasonality and year-over-year changes cannot establish business growth.
- No driver identifiers, actual supply, wait time, trip cost, commission, refunds, coordinates or verified currency/unit metadata. Revenue is a proxy defined as completed booking value, assumed INR; not Uber's recognized net revenue. Distance is assumed km. Incomplete booking values are recorded separately, not counted as completed revenue.
- Missing payment and distance for cancellations are structural. Cannot infer cancellation rate by payment method; Q30 covers only recorded payments. Invalid distances/ratings are nulled, so measured distance totals exclude invalid/missing values.
- First-time/returning/regular means completed ride count during this dataset only, not lifetime history. Random resampling can inflate repeated customer behavior.
- Location names are source categories, not verified geocodes. No causal inference or forecast is attempted.

## Folder map
```
Uber-Analytics/
  data/raw/                 Six messy CSV tables
  data/cleaned/             Six cleaned CSV tables
  data/master/              uber_master.csv for Power BI
  notebooks/                Python generation and cleaning scripts + walkthrough notebook
  sql/business_queries.sql  30 stakeholder queries (SQLite)
  sql/run_analysis.py       Load CSVs and run every query
  sql/results/              Actual results, q01–q30
  dashboard/                Dashboard planning notes
  memo/                     Data dictionary, question list, defect log, cleaning audit
  requirements.txt
  README.md
```

## Run locally
Python 3.10+ recommended. From the extracted project directory:
```bash
pip install -r requirements.txt
python notebooks/clean_data.py
python sql/run_analysis.py
```
Raw data is included; regeneration is optional. To regenerate using your original workbook:
```bash
python notebooks/generate_raw.py "path/to/UBER-PowerBI-Project.xlsx"
python notebooks/clean_data.py
python sql/run_analysis.py
```
SQLite is included in Python. Queries use SQLite functions and boolean aggregation; adapt date functions and boolean expressions for MySQL/SQL Server. Open `notebooks/cleaning_walkthrough.ipynb` in Jupyter or VS Code for step-by-step study. Original supplied workbook and requirements document are not redistributed in this ZIP.
