# COVID-19 Data Pipeline with SQLMesh

Simple demo showing SQLMesh with automated S3 data ingestion, transformations, and joins.

## Quick Start

```bash
conda create -n sqlmesh python=3.13
pip install sqlmesh

conda activate sqlmesh
sqlmesh plan --auto-apply       # Execute pipeline (downloads S3 data + runs transformations)
```

## What It Does

✅ **Auto S3 Ingestion**: Python models download COVID-19 data from two S3 sources  
✅ **Transformations**: UNION, aggregations, date parsing  
✅ **Incremental Processing**: Time-based models  
✅ **Data Quality**: Built-in audits  
✅ **On-Demand Processing**: Run with specific date ranges

## Pipeline

![Data Lineage](z_docs/lineage.png)

1. **Raw Data** (Python incremental models)
   - `covid_demo.us_daily_raw` - US national data from S3 (incremental by time)
   - `covid_demo.states_daily_raw` - State-level data from S3 (incremental by time)

2. **Transformations** (SQL models)
   - `covid_demo.daily_summary` - Combined US + state data
   - `covid_demo.monthly_aggregates` - Monthly rollups with audits

## Sample Query

```bash
sqlmesh fetchdf "SELECT year_month, state, max_positive_cases FROM covid_demo.monthly_aggregates WHERE state IN ('CA','NY','TX') ORDER BY max_positive_cases DESC LIMIT 5"
```

**Result**: Top states by COVID cases, aggregated monthly

## Tech Stack

- **SQLMesh**: Data pipeline orchestration
- **DuckDB**: Local analytics database  
- **Python**: S3 data ingestion with boto3
- **S3**: COVID-19 data lake (anonymous access)

## Usage

```bash
# Initial setup
sqlmesh plan --auto-apply

# Run with specific date range
sqlmesh plan dev --start 2021-03-01 --end 2021-03-07 --auto-apply
```
