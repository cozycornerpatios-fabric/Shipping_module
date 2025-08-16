# Shipping Queries

This directory contains SQL queries for the shipping application.

## shipping_comparison_query.sql

This query performs comprehensive shipping rate analysis by:

1. **Computing Dimensional Weight**: Calculates `(length * width * height) / 166.0` and rounds up to the next whole pound using `CEIL()`

2. **Determining Billable Weight**: Uses `GREATEST()` to select the higher of actual weight vs dimensional weight

3. **Joining Rate Tables**: Links orders to both FedEx and UPS rate tables based on billable weight

4. **Comparing Costs**: Provides a comparison showing which carrier is cheaper and by how much

### Query Output Columns:

- `order_no`: The order identifier
- `actual_weight`: Original package weight in pounds
- `dim_weight_rounded`: Dimensional weight rounded up to next whole pound
- `billable_weight`: The higher of actual vs dimensional weight (used for billing)
- `fedex_total`: Total FedEx shipping cost
- `ups_total`: Total UPS shipping cost
- `comparison`: Text description of which carrier is cheaper and by how much

### Usage:

```sql
-- Run the query directly in Supabase SQL editor
-- Make sure all three tables (orders, fedex_rate, ups_rate) have data
```

### Notes:

- The query uses LEFT JOINs to handle cases where rates might not exist for certain weights
- NULL checks ensure only complete order records are processed
- Results are ordered by order number for easy review 