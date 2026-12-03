# World Demographics & Wealth Analytics — ETL Pipeline & SQL Analysis

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Star%20schema-003B57?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)

> End-to-end **ETL + SQL analytics** project: extract country-level demographics and wealth indicators from a public API, load a small **SQLite star schema**, and explore regional gaps with window functions, `CASE WHEN` profiling, and four decision-oriented charts.

---

## Business context

Population size and economic output do not move together. This project builds a clean, queryable warehouse so those two dimensions can be compared at regional and country level, without letting a global aggregate row distort the statistics.

* **Source:** public API [worldfactbook.io](https://worldfactbook.io/api/v1/countries/) (no API key required).
* **Transformations:** keep `name`, `region`, `capital`, `population`, `gdp`, and `gdpPerCapita`; drop rows with missing GDP or region; exclude the aggregate `World` row; cast population to numeric.
* **Output:** SQLite warehouse `world_demographics.db` (generated locally, git-ignored).

---

## Architecture & data flow

```text
worldfactbook.io API  (/api/v1/countries/)
        │  GET (JSON)
        ▼
  etl_countries.py
        │  pandas cleaning + World-row exclusion
        │
        ├────────► dim_regions          (region_name, id_region)
        └────────► fact_countries       (country_name, capital, population,
                                         gdp, gdpPerCapita, id_region)
                          │
                          ▼
                 analyse.ipynb
                   SQL (JOIN, RANK() OVER, CASE WHEN, MIN/AVG/MAX)
                   + Seaborn / Matplotlib charts
```

---

## Project structure

```text
World_Demographics_Analytics/
├── etl_countries.py          # Extract, clean, and load the SQLite star schema
├── analyse.ipynb             # SQL analyses and chart generation
├── 1_vision_macro.png        # Total GDP by region
├── 2_vision_micro.png        # Top 3 GDP per capita by region
├── 3_profilage.png           # Count of countries by economic profile
├── 4_inegalites.png          # Wealth spread (max − min GDP per capita) by region
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite file `world_demographics.db` is created at runtime next to the scripts and is git-ignored.

---

## Analyses & charts

The notebook documents four complementary views of the same warehouse:

### 1. Macro view — population versus GDP by region

`1_vision_macro.png` — regions ranked by total GDP after an `INNER JOIN` of `dim_regions` and `fact_countries`.

![Macro view: total GDP by region](1_vision_macro.png)

### 2. Micro view — top 3 GDP per capita in each region

`2_vision_micro.png` — `RANK() OVER (PARTITION BY region_name ORDER BY gdpPerCapita DESC)` keeps the three highest GDP-per-capita countries per region.

![Micro view: top 3 GDP per capita by region](2_vision_micro.png)

### 3. Economic typologies

`3_profilage.png` — a `CASE WHEN` rule set segments countries into hyper-powers, rich micro-states / financial hubs, emerging giants, and standard economies.

![Economic typologies](3_profilage.png)

### 4. Regional wealth gaps

`4_inegalites.png` — for each region, minimum, average and maximum GDP per capita, and the spread between the richest and the poorest observations.

![Regional wealth gaps](4_inegalites.png)

---

## How to run

```bash
# 1. Clone the repository
git clone https://github.com/Ilyass-alami-data/World_Demographics_Analytics.git
cd World_Demographics_Analytics

# 2. Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Run the ETL (creates world_demographics.db next to the script)
python etl_countries.py

# 4. Open the notebook and run all cells to rebuild the analyses and charts
jupyter notebook analyse.ipynb
```
