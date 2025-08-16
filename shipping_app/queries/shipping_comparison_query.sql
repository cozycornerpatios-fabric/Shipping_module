-- Shipping Rate Comparison Query
-- This query computes dimensional weight, billable weight, and compares FedEx vs UPS rates
-- Created: 2025-01-27

SELECT 
    o.order_no,
    o.weight AS actual_weight,
    CEIL((o.length * o.width * o.height) / 166.0) AS dim_weight_rounded,
    GREATEST(o.weight, CEIL((o.length * o.width * o.height) / 166.0)) AS billable_weight,
    fr.total AS fedex_total,
    ur.total AS ups_total,
    CASE
        WHEN fr.total < ur.total
            THEN 'FedEx is cheaper than UPS by ' || (ur.total - fr.total)
        ELSE 'UPS is cheaper than FedEx by ' || (fr.total - ur.total)
    END AS comparison
FROM 
    public.orders o
    LEFT JOIN public.fedex_rate fr ON GREATEST(o.weight, CEIL((o.length * o.width * o.height) / 166.0)) = fr.weight
    LEFT JOIN public.ups_rate ur ON GREATEST(o.weight, CEIL((o.length * o.width * o.height) / 166.0)) = ur.weight
WHERE 
    o.length IS NOT NULL 
    AND o.width IS NOT NULL 
    AND o.height IS NOT NULL 
    AND o.weight IS NOT NULL
ORDER BY 
    o.order_no; 