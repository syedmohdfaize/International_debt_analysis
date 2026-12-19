# 📈 International Debt Analysis
This project provides an end-to-end analysis of international external debt using the World Bank International Debt Statistics (IDS) dataset.

## 🎯 Project Overview
The International Debt Analysis System is an end-to-end data analytics project designed to analyze international debt data across countries, years, regions, income groups, and debt indicators. 
The project covers the complete analytics lifecycle from raw data to final business insights using Python/Pandas, MatplotLib, Sql, Streamlit and PowerBI.

## 📌 Objectives
1. **Data Cleaning & EDA:** Cleaned raw datasets and analyzed debt trends using Python (Pandas, Matplotlib) in Jupyter Notebooks.
2. **MySQL Database:** Organized and stored cleaned data across three connected tables: `countries`, `indicators` and `debt`.
3. **SQL Queries:** Executed 30 analytical queries using Streamlit, covering aggregations, rankings, window functions, and cumulative calculations.
4. **Power BI Dashboard:** Developed an interactive, multi-page Power BI dashboard connected to MySQL, featuring navigation buttons for seamless report exploration.

## 🛠️ Tools Used
- Python
- Pandas, Matplotlib and Seaborn
- Jupyter Notebook
- Streamlit
- Power BI


## 🧭 Key Analysis
- Global external debt trends from 2000 to 2024.
- Top 10 countries by external debt.
- Country-wise debt comparisons.
- Regional debt analysis.
- Year-over-year debt growth.
- Country debt rankings.
- Debt contribution percentages.
- Indicator-wise debt analysis.
- Categorize countries into Low, Medium, and High Debt

## 🚀 Project Workflow
### Phase 1: Data Cleaning
- Detects duplicate country-year-indicator records.
- Excludes identified aggregate country groups.
- Handles missing data by ffill and bfill.
- Melt yearly debt changes for easy readability.
- Uses consistent format for data values.

### Phase 2: EDA
- Statistical charts and reports using Matplotlib.
- Analyzed external debt trends across countries and years.
- Compared external debt levels across different countries.
- Identified patterns, trends, and variations in international debt.
- Classified debt indicators based on their respective categories and topics.

### Phase 3: SQL Database Creation
- MySQL database creation and data import.
- Stored clean data across 3 connected tables (countries, indicators, debt).
- Established relationships between tables using primary and foreign keys.

### Phase 4: SQL Queries in Streamlit
- Executed 30 business queries (aggregations, rankings, window functions, and cumulative calculations).
- Interactive dashboard development using Streamlit.
- Implemented SQL queries using GROUP BY, JOIN, ORDER BY, and aggregate functions.

### Phase 5: Power BI Dashboard
- **Dashboard (Overview):** High-level KPIs, top 10 indebted countries, regional/income breakdowns, and 25-year debt trend lines..
- **Country Based Analysis:** Detailed country metrics, cumulative debt over time, nations exceeding average global debt, and top/bottom debtor lists..
- **Regional and Income group Analysis:** Breakdown of top indicators, indicators above average, and top 3 countries per debt indicator.
- **DAX Formulas:** DAX Calculations for calculating metrics.

## Database Architecture

| Table | Purpose |
|-------|-------------|
| countries | Country Meta and region information |
| indicators | Indicators and their topics |
| debt | Debt value by different indicators in years |

## ⚙️ Installation and Setup
#### 1. Clone Repository & Install Dependencies
```powershell
git clone https://github.com/syedmohdfaize/International_debt_analysis.git
cd International-Debt-Analysis

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```
#### 2. Configure MySQL Database
Ensure MySQL Server is installed and running.

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=international_debt_analysis
```

Run the SQL scripts in MySQL Workbench:

1. `sql/01_create_database.sql`
2. `sql/02_add_metadata_tables.sql`

> Security:  Never commit your `.env` file to GitHub.

#### 3. Import & Validate Data
```powershell
python data_import.py --stage-only
```

After reviewing the validation results:

```powershell
python data_import.py --confirm-replace
```

> Important: Back up your database before running the production refresh. This command replaces data in six production tables.

#### 4. Run Streamlit Dashboard

```powershell
python -m streamlit run app.py
```

## 👤 Author
Syed Mohamed Faize
