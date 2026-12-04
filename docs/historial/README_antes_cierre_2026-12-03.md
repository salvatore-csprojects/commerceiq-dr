# CommerceIQ — E-Commerce Intelligence

End-to-end analytics portfolio project using public historical Olist e-commerce data (2016–2018).

## Business objective
Support decisions about order value, delivery reliability, customer behavior and satisfaction, using reproducible SQL analytics and a carefully evaluated predictive model.

## Project scope
See `docs/01_project_charter.md`, `docs/02_kpi_dictionary.md`, and `docs/03_acceptance_criteria.md`.

## Phase 1 — environment check
On macOS, in Terminal:

```bash
bash scripts/mac_audit.sh
```

This is read-only: it does not install software or change macOS settings. Share its output (check for any personal directories first).

## Roadmap
1. Define the business case and metric contracts.
2. Load Olist CSVs into PostgreSQL and audit data quality.
3. Build tested SQL analytical models; avoid multiplying values by joining one-to-many tables.
4. Develop BI dashboards with reusable metrics.
5. Train and validate a late-delivery prediction model without data leakage.
6. Publish reproducible documentation and a limitations-aware executive report.

## Data
Official source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Do not commit raw exports or credentials. Download data in Phase 2 after inspecting the dataset's applicable terms.

## Status
Phase 1: project charter and environment audit prepared. No dataset imported, analysis performed, or ML model trained yet.
