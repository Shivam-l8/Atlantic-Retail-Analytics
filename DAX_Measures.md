# DAX measure reference

All report performance metrics compare Jan–Nov 2026 with Jan–Nov 2025. Month slicers filter both periods. Holdout metrics use only forecast rows.

## Net Sales

Net sales Jan-Nov 2026; CAD.

```dax
Net Sales = CALCULATE(DIVIDE(SUM('Sales'[Sales Cents]),100), Period[Year] = 2026)
```

## Prior Sales



```dax
Prior Sales = CALCULATE(DIVIDE(SUM(Sales[Sales Cents]),100),Period[Year]=2025)
```

## Sales Growth



```dax
Sales Growth = DIVIDE([Net Sales]-[Prior Sales],[Prior Sales])
```

## Sales Target

Matched prior-year month, store, and SKU net sales × 1.055.

```dax
Sales Target = CALCULATE(DIVIDE(SUM('Sales'[Target Cents]),100), Period[Year] = 2026)
```

## Target Attainment



```dax
Target Attainment = DIVIDE([Net Sales],[Sales Target])
```

## Target Variance



```dax
Target Variance = [Net Sales]-[Sales Target]
```

## Cost of Goods



```dax
Cost of Goods = CALCULATE(DIVIDE(SUM('Sales'[COGS Cents]),100), Period[Year] = 2026)
```

## Gross Profit



```dax
Gross Profit = [Net Sales]-[Cost of Goods]
```

## Gross Margin



```dax
Gross Margin = DIVIDE([Gross Profit],[Net Sales])
```

## Units Sold



```dax
Units Sold = CALCULATE(DIVIDE(SUM('Sales'[Units]),1), Period[Year] = 2026)
```

## Promo Sales



```dax
Promo Sales = CALCULATE(DIVIDE(SUM('Sales'[Promo Sales Cents]),100), Period[Year] = 2026)
```

## Promo Share



```dax
Promo Share = DIVIDE([Promo Sales],[Net Sales])
```

## Discount Value



```dax
Discount Value = CALCULATE(DIVIDE(SUM('Sales'[Discount Cents]),100), Period[Year] = 2026)
```

## Average Selling Price



```dax
Average Selling Price = DIVIDE([Net Sales],[Units Sold])
```

## Store Sales Share



```dax
Store Sales Share = DIVIDE([Net Sales],CALCULATE([Net Sales],ALLSELECTED(Store[Store])))
```

## Store Sales Rank



```dax
Store Sales Rank = RANKX(ALLSELECTED(Store[Store]),[Net Sales],,DESC,Dense)
```

## Demand



```dax
Demand = CALCULATE(DIVIDE(SUM('Inventory'[Demand Units]),1), Period[Year] = 2026)
```

## Fulfilled



```dax
Fulfilled = CALCULATE(DIVIDE(SUM('Inventory'[Fulfilled Units]),1), Period[Year] = 2026)
```

## Lost Demand



```dax
Lost Demand = CALCULATE(DIVIDE(SUM('Inventory'[Lost Units]),1), Period[Year] = 2026)
```

## Stockout Days



```dax
Stockout Days = CALCULATE(DIVIDE(SUM('Inventory'[Stockout SKU Days]),1), Period[Year] = 2026)
```

## Observed Days



```dax
Observed Days = CALCULATE(DIVIDE(SUM('Inventory'[Observed SKU Days]),1), Period[Year] = 2026)
```

## Lost Sales Estimate



```dax
Lost Sales Estimate = CALCULATE(DIVIDE(SUM('Inventory'[Lost Sales Cents]),100), Period[Year] = 2026)
```

## Waste Cost



```dax
Waste Cost = CALCULATE(DIVIDE(SUM('Inventory'[Waste Cost Cents]),100), Period[Year] = 2026)
```

## Waste Units Total



```dax
Waste Units Total = CALCULATE(DIVIDE(SUM('Inventory'[Waste Units]),1), Period[Year] = 2026)
```

## Receipt Quantity



```dax
Receipt Quantity = CALCULATE(DIVIDE(SUM('Inventory'[Receipt Units]),1), Period[Year] = 2026)
```

## Inventory Day Value



```dax
Inventory Day Value = CALCULATE(DIVIDE(SUM('Inventory'[Inventory Value Days Cents]),100), Period[Year] = 2026)
```

## Fill Rate

Units fulfilled divided by simulated demand.

```dax
Fill Rate = DIVIDE([Fulfilled],[Demand])
```

## Stockout Rate

Percent of store-SKU-day observations with unmet demand.

```dax
Stockout Rate = DIVIDE([Stockout Days],[Observed Days])
```

## Average Inventory per SKU Day



```dax
Average Inventory per SKU Day = DIVIDE([Inventory Day Value],[Observed Days])
```

## Lost Demand Rate



```dax
Lost Demand Rate = DIVIDE([Lost Demand],[Demand])
```

## Holdout Demand



```dax
Holdout Demand = SUM(Forecast[Actual Units])
```

## Rolling Forecast



```dax
Rolling Forecast = SUM(Forecast[Rolling Units])
```

## Seasonal Forecast



```dax
Seasonal Forecast = SUM(Forecast[Seasonal Units])
```

## Rolling Absolute Error



```dax
Rolling Absolute Error = SUM(Forecast[Rolling Error])
```

## Seasonal Absolute Error



```dax
Seasonal Absolute Error = SUM(Forecast[Seasonal Error])
```

## Rolling WMAPE

Weighted absolute error; sums store-category-week absolute errors before division.

```dax
Rolling WMAPE = DIVIDE([Rolling Absolute Error],[Holdout Demand])
```

## Seasonal WMAPE



```dax
Seasonal WMAPE = DIVIDE([Seasonal Absolute Error],[Holdout Demand])
```

## Rolling Bias



```dax
Rolling Bias = DIVIDE(SUM(Forecast[Rolling Bias Units]),[Holdout Demand])
```

## Seasonal Bias



```dax
Seasonal Bias = DIVIDE(SUM(Forecast[Seasonal Bias Units]),[Holdout Demand])
```

## WMAPE Improvement



```dax
WMAPE Improvement = [Seasonal WMAPE]-[Rolling WMAPE]
```
