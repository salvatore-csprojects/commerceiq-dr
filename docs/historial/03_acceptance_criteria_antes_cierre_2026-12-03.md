# Deliverables and acceptance criteria

## Phase 1: definition and tooling
- [ ] Business charter and stakeholder questions reviewed.
- [ ] KPI dictionary versioned; assumptions flagged.
- [ ] macOS audit reviewed and toolchain selected.
- [ ] Git repo initialized locally; no datasets or secrets committed.

## Phase 2: acquisition and data quality
- [ ] Official dataset acquired with source/terms documented.
- [ ] Raw tables loaded with row counts, schema, key checks and a repeatable process.
- [ ] Quality report lists duplicates, nulls, orphan keys, date inconsistencies and remediation.

## Phase 3: SQL & analytics
- [ ] Documented SQL models at order and item grains.
- [ ] At least 10 meaningful queries using joins, CTEs, window functions, and cohort analysis.
- [ ] KPI reconciliation and automated tests catch join-driven double counting.

## Phase 4: BI and communication
- [ ] Tableau dashboard with overview, customer, delivery and satisfaction sections.
- [ ] Metric descriptions, filter behavior, historical date coverage and limitations visible.
- [ ] Executive memo with at least 3 evidence-backed actions and no unsupported causal claims.

## Phase 5: predictive ML
- [ ] Define prediction timing and feature availability in writing.
- [ ] Compare a simple baseline to trained models using temporal split.
- [ ] Publish precision, recall, F1, PR-AUC, confusion matrix and error analysis.
- [ ] State expected limitations and a hypothetical use case rather than asserting real deployment ROI.

## Phase 6: portfolio publication
- [ ] One-command documented repeatability where practical, with requirements pinned.
- [ ] README contains architecture, screenshots, verified results, limitations and reproduction steps.
- [ ] `.gitignore` excludes raw data, environments, generated secrets and system files.
