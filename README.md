# Executive BI Dashboard - Superstore Sales

Interactive Streamlit dashboard for Assignment 3 (BIDM).

## Dataset
Sample Superstore (US retail orders, 9,994 rows) - `data/superstore.csv`.
Source: https://github.com/leonism/sample-superstore (empty rows removed).

## Features
- 3 filters: Region, Category, Year
- 4 KPI cards with deltas (vs previous year) and a margin target
- 4 Plotly charts: monthly trend, profit by sub-category, sales share by segment, avg discount vs margin scatter
- Automatic text insight that updates with the filters
- Download filtered data as CSV
ِ
## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Screenshots
![Dashboard 1](screenshots/dashboard(1).png)
![Dashboard 2](screenshots/dashboard(2).png)
## Live app
https://superstore-bi-dashboard-qqewn3596gge4fvktsbwvi.streamlit.app/
## Business Recommendations
1. Limit discounts above 30%: those orders lose money overall.
2. Review or reprice loss-making sub-categories (e.g. Tables, Bookcases) shown in the profit chart.
3. Focus marketing on the West/East regions and the Technology category, which has the highest sales and profit.

(Sales also peak every Sep-Dec: plan stock and campaigns around that.)
