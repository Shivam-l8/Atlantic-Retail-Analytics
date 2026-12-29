# Atlantic Retail Intelligence — analytical case study

**Shivam Sangwan | Computer Science, Acadia University | Power BI · SQL · Python**

A fictional five-store Nova Scotia grocery network needs to understand sales growth, product profitability, availability and demand-planning performance. The dataset is entirely synthetic; it neither represents a real retailer nor includes private employer data.

## Open and explore

- [Interactive browser report](https://shivam-l8.github.io/portfolio/analytics/retail/)
- Download the ZIP, extract the full folder, and open `AtlanticRetail.pbip` in a recent **Power BI Desktop on Windows** that supports PBIP and PBIR. The semantic model uses embedded, compressed CSV data through Power Query; no local data path or credentials are required. Refresh to load the model. Save As PBIX if needed.
- The separate HTML preview opens with any modern browser, including on macOS. It is not Power BI Service or a native Power BI render.
- The PBIP JSON structure, query bindings, layout bounds and data totals were statically validated. Power BI Desktop execution requires Windows and has not been tested.

## Business findings | Jan–Nov 2026

| Metric | Result |
|---|---:|
| Net sales | CAD $3,260,185.40 |
| Comparable growth | +10.32% |
| Gross margin | 30.89% |
| Target attainment | 104.57% |
| Demand fill rate | 98.78% |
| Estimated lost sales | CAD $32,937.45 |
| Waste cost | CAD $82,807.15 |
| Rolling baseline holdout WMAPE | 8.18% |
| Seasonal baseline holdout WMAPE | 8.70% |

**Suggested decisions:** investigate Valley Fresh produce first (CAD $3,547.60 modeled lost-sales exposure across Jan–Nov 2026); examine supplier timing and service before increasing buffers, because waste cost also matters. Evaluate the rolling-four-week baseline for replenishment using a further holdout and segment-level performance. Neither estimated lost sales nor simulated results represent realized financial benefits. Promotional share is descriptive, not causal.

## What the report demonstrates
- Four report pages: sales and scorecard, profitability and promotions, availability and inventory, demand planning.
- 40 explicit DAX measures, 8 import tables, 11 one-to-many relationships, 51 native visual containers, cross-filtering and slicers.
- Python deterministic transaction/inventory simulation, SQLite SQL CTEs, GROUP BY, CASE, conditional aggregation, LAG, moving windows, DENSE_RANK, safe denominators and validation.
- One-week-ahead walk-forward forecast evaluation on 12 complete weeks from Sep 7 to Nov 29, 2026. Rolling 4 preceding weeks vs seasonal naive 52 weeks prior. WMAPE is sum of absolute store-category-week errors / sum actual demand, not average per-row percentage error.
- Integer cents, fact/dimension grain, separate sales/inventory and forecast measures. Target equals 105.5% of comparable prior-year SKU/store/month sales; January–November excludes December in both report years.
- Data quality checks for stock conservation, demand reconciliation, keys, nonnegative values, fact-to-aggregate totals and forecast coverage.

## Reproduce the analysis

Requires Python 3.10+ (standard library only), SQLite bundled with Python.

```sh
python3 analytics/build_warehouse.py --output regenerated
python3 analytics/build_warehouse.py --output regenerated --database retail.sqlite
```

The pipeline generates 83,880 daily rows from Jan 1, 2025 through Nov 30, 2026 (5 stores × 24 products × 699 days). The public package includes the aggregated monthly and weekly CSV extracts; the optional SQLite database is built locally, not published. The embedded model snapshot and browser preview are authored from those extracts. Regenerated CSVs reproduce the numbers; changes to the simulation require updating the embedded report snapshot. The seed is 20261228.

## Semantic model

| Table | Grain |
|---|---|
| Period | 22 comparable year/month rows |
| Store | 5 fictional locations |
| Category | 6 categories |
| Product | 24 SKUs |
| Sales | 2,640 store-SKU-month rows |
| Inventory | 2,640 store-SKU-month rows |
| Forecast Week | 12 complete weeks |
| Forecast | 360 store-category-week rows |

Store and Category link independently to both monthly facts and the forecast fact; Product and Period link to monthly facts. Forecast Week links only to Forecast. One-direction dimension-to-fact filters. Month selections apply to both 2025/2026 comparisons; the forecast report has separate time scope.

## Files

- `AtlanticRetail.pbip`, `AtlanticRetail.Report/`, `AtlanticRetail.SemanticModel/` — editable Power BI project.
- `Atlantic_Retail_Preview.html` — standalone browser report.
- `analytics/build_warehouse.py`, `analytics/retail_model.sql` — reproducible data and transformation code.
- `DAX_Measures.md` — explicit measure definitions.
- `data/` — aggregates, dimensions, summary.
- `INTERVIEW_GUIDE.md` — walkthrough and questions to practice.

## Limitations

This is a simulated BI portfolio exercise, not a production deployment or real employer work. Actual lost demand is not directly observable from retail sales alone; gross margin excludes operating costs and waste; target and replenishment assumptions are illustrative. Forecast baselines are evaluated on one holdout window and do not establish production accuracy. The native report has not been opened in Windows Power BI Desktop.
