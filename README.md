# DummyJSON ETL Pipeline

## Overview
This project builds an end-to-end Data Engineering pipeline:

- Extract carts data from DummyJSON API
- Store raw JSON files
- Transform nested JSON into staging tables
- Load data into PostgreSQL
- Build a Star Schema (fact + dimensions)
- Run analytical KPI queries

## Architecture
API → raw (JSON) → staging (CSV) → PostgreSQL → fact/dimension tables

## Tables
### Staging
- stg_carts (1 row per cart)
- stg_cart_items (1 row per product in cart)

### Analytics
- dim_products
- dim_users
- fact_sales (granularity: 1 row per product per cart)

## How to Run
```bash
python run_pipeline.py