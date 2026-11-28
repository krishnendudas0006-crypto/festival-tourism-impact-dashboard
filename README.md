
# Festival & Event Impact Analytics – India

An end-to-end Data Analytics portfolio project exploring how major Indian festivals and events relate to tourism demand, hotel occupancy and modeled local economic activity.

## Important data note
`data/festival_tourism_synthetic.csv` is **synthetic / simulated data** generated for learning and dashboard demonstration. It is not official government, hotel, railway, airport or business data. Do not present its values as real-world facts.

## Included
- `data/festival_tourism_synthetic.csv` – daily synthetic dataset (2023–2025)
- `app.py` – interactive Streamlit dashboard with 3 pages
- `sql/analysis_queries.sql` – SQL analysis examples
- `notebooks/eda_starter.py` – Python EDA starter script
- `reports/project_report.md` – report template with method, limitations and recommendations
- `requirements.txt` – dependencies

## Run locally
1. Install Python 3.10 or later.
2. Extract the ZIP.
3. Open a terminal in the project folder.
4. Run:

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL (usually http://localhost:8501).

## Dashboard pages
1. **Tourism Overview** – KPI cards, monthly arrivals, state comparison, top festivals, domestic/foreign mix.
2. **Festival Impact Analysis** – before/during/after comparisons, hotel occupancy and arrivals-vs-occupancy scatter.
3. **Economic Impact** – modeled revenue by sector, festival and city, plus capacity-pressure flags.

## Dataset fields
Date, State, City, Festival, Festival_Type, Festival_Start_Date, Festival_End_Date, Tourist_Arrivals, Domestic_Tourists, Foreign_Tourists, Hotel_Occupancy, Average_Room_Rate, Hotel_Bookings, Flight_Arrivals, Train_Passengers, Restaurant_Revenue, Local_Business_Revenue, Transport_Revenue, Hotel_Revenue, Festival_Attendance, Temperature, Rainfall, Year, Month, Day, Is_Festival_Period, Days_From_Festival.

## Analytical definitions
- Before: festival-relative day -14 to -1.
- During: festival-relative day 0 to +3 for the dashboard comparison.
- After: festival-relative day +4 to +14.
- Festival growth % = (during average daily arrivals - before average daily arrivals) / before average daily arrivals × 100.
- Modeled revenue = hotel + restaurant + transport + local-business revenue columns.

## Recommended next step for a real-world version
Replace the synthetic CSV with verified official data, preserve source URLs and extraction dates, document missing values, and compare matched periods across multiple years. Potential sources include Ministry of Tourism, state tourism departments, event organizers, airport/railway authorities and participating hotels. Validate definitions and geographic coverage before combining sources.

## Portfolio talking points
- Built a reproducible data pipeline and interactive dashboard.
- Used festival-relative windows for event impact comparison.
- Examined tourism demand, accommodation pressure and revenue composition.
- Communicated limitations and avoided treating correlation as causation.
