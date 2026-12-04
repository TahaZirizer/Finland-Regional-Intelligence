# Finland Regional Intelligence

[![CI](https://github.com/TahaZirizer/Finland-Regional-Intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/TahaZirizer/Finland-Regional-Intelligence/actions/workflows/ci.yml)

An interactive dashboard of population and unemployment trends across all 308 Finnish municipalities, built on official open data from Statistics Finland.

**▶ Live app:** https://finland-regional-intelligence-asghpotmwmzkqpas4gc5tz.streamlit.app/

## What it does

- Downloads official data automatically from the Statistics Finland PxWeb API (no manual CSV downloads)
- Validates data quality: duplicates, missing values, ranges, full year coverage
- Stores the data in a SQLite database with a joined view for SQL analysis
- Calculates population growth, average yearly growth and municipality rankings
- Compares Lappeenranta with other Finnish university cities
- Links population growth to unemployment (scatter plot + correlation)
- Interactive Streamlit dashboard with filters, charts and CSV export
- Automated tests with pytest, run on every push with GitHub Actions

## Data sources

| Dataset | Statistics Finland table | Indicator |
|---|---|---|
| Population | 11ra – Key figures on population by region | Population 31 Dec |
| Unemployment | 115x – Key indicators of employment statistics by area | Unemployment rate, 18–64 year olds, % |

API codes are read from the table metadata at runtime instead of being hardcoded, so the pipeline keeps working when Statistics Finland renames identifiers (as it did in June 2026).

## Tech stack

Python · pandas · requests · SQLite · Streamlit · Plotly · pytest · Git/GitHub

## Project structure

```text
Finland-Regional-Intelligence/
├── app.py                    # Streamlit dashboard
├── src/
│   ├── config.py             # paths, tables, comparison group
│   ├── pxweb.py              # generic Statistics Finland API client
│   ├── data_loader.py        # population download
│   ├── unemployment_loader.py
│   ├── validate_data.py      # data quality checks
│   ├── analysis.py           # growth, rankings, comparisons
│   ├── database.py           # SQLite database + example SQL
│   └── pipeline.py           # download -> validate -> database
├── tests/                    # pytest tests (no internet needed)
├── data/                     # generated, not committed
├── requirements.txt
└── README.md
```

## Run it locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows
pip install -r requirements.txt

python -m src.pipeline              # download, validate, build database
python -m src.analysis              # print key findings
python -m src.database              # run example SQL queries
python -m pytest -v                 # run tests
streamlit run app.py                # open the dashboard
```

## Notes and limitations

- Statistics Finland uses current municipality boundaries for the whole time series, so municipal mergers can affect long-term comparisons.
- The university-city list is a selected comparison group, not a complete list.
- About 20 municipality-year unemployment values are blank in the source data and are excluded from charts.
- Correlation between growth and unemployment shows association, not causation.

## Author

**Taha Zirizer** – LUT University · GitHub: [@TahaZirizer](https://github.com/TahaZirizer)
