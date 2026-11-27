\# Airtel Telecom Analytics



\*\*Domain C — Network Usage | Group 3\*\*



An interactive Streamlit and Plotly dashboard for analysing

network usage, subscriber activity and data demand.



\## Dashboard



\- Overview: Network usage patterns, subscriber counts and

&#x20; plan allowance utilisation.

\- Detail: Monthly network usage, A/B comparison and device analysis.



\## Intended audience



Network Capacity Planner.



\## Run locally



Install dependencies:



&#x20;   python -m pip install -r dashboard/requirements.txt



Place the supplied database at:



&#x20;   data/raw/airtel.db



Run the dashboard:



&#x20;   python -m streamlit run dashboard/app.py



\## Filters



\- Connection type

\- Experiment group: A, B or All

\- Selected month in Detail



\## Data and privacy



The database is not included in this repository.

Obtain the approved project database separately.



\## Project structure



\- dashboard/app.py — Streamlit dashboard

\- dashboard/requirements.txt — Dashboard dependencies

\- notebook/ — Analysis notebooks

\- sql/ — SQL queries

\- reports/ — Project reports

\- .streamlit/config.toml — Dashboard configuration

