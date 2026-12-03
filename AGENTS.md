# Project
BUS 310 RideShare analysis. Question: Which of the four cities generates the most collected revenue from completed trips, and how much of the gap between cities comes from completed-trip volume versus average collected revenue per trip?
Segment: Completed trips only (trips.status = 'completed', 16,827 trips, Jan 2022 – Jun 2024), grouped by pickup city (locations.city via trips.pickup_location_id); collected revenue = payments.amount when payments.status = 'success', and failed or refunded payments count as $0.

# Rules
- The database is read-only. Never try to change it.
- Save every SQL query I rely on as a .sql file in queries/.
- Run t-tests, chi-squared and regression in Python (analysis/), not in SQL.
- After every filter or join, report n and how many rows were dropped.
- Before new work, reproduce the baseline: 16,827 completed trips, mean fare $35.93, SD $26.44.
- Never write passwords or keys into files.
- Keep requirements.txt and README.md up to date.

# Commands
- Install: pip install -r requirements.txt
- Dashboard: streamlit run app.py