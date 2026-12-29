# 90-second interview walkthrough

Practice this only after reproducing the SQL and exploring the dashboard yourself.

1. **Business question:** A fictional grocery network needs to grow sales and protect margin while improving availability.
2. **Data engineering:** I can show the Python store-SKU-day simulation and SQL transformations. We establish a primary key, reconcile opening stock + receipts − sales − waste to closing stock, and aggregate to comparable reporting grains.
3. **BI:** Explain why the semantic model separates sales, inventory and forecast facts, with shared dimensions and explicit measures. Demonstrate store/category/month filters. Gross margin is total gross profit / total net sales, not the average of SKU margins.
4. **Decision:** The modeled network grew 10.3% YoY. Valley Fresh produce has the largest estimated lost-sales exposure among store/category combinations. Investigate supplier timing and replenishment, balancing sales availability against shrink.
5. **Predictive analysis:** Compare the four-week rolling baseline at 8.18% WMAPE with 52-week seasonal naive at 8.70% on identical holdout data. Both predictions use only prior weeks. Explain negative forecast bias and the need for further validation.
6. **Limitations:** The dataset is entirely fictional; the insights are illustrative, and lost demand is known only because this is a simulation. Native PBIP requires a Windows Desktop verification.

## Questions to be ready for

- Why is the fact grain important? How do you prevent duplicate counting across fact tables?
- What changes when a filter is applied? Why are relationships single-direction?
- Why compare Jan–Nov in both years? How is target attainment computed?
- Why WMAPE instead of MAPE for low-volume categories?
- How did you prevent look-ahead leakage in SQL window functions?
- What would you need to estimate true lost sales on real data?
- How would you deploy refreshes, row-level security and incremental loads in production? Those features are not implemented in this prototype.
- How would you establish causal promotion lift?

## Resume project entry (adapt after hands-on review)

**Atlantic Retail Intelligence | Power BI, SQL, Python**
- Designed a reproducible fictional grocery BI case study spanning 83,880 store-SKU-day observations, with a star-schema-style semantic model and 40 DAX measures.
- Analyzed comparable sales, product margins, stockout exposure and waste; implemented and compared two demand forecast baselines on a 12-week walk-forward holdout.
