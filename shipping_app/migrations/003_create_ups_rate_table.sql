-- Migration: 003_create_ups_rate_table.sql
-- Description: Create ups_rate table for storing UPS shipping rates
-- Created: 2025-01-27

-- Create ups_rate table
CREATE TABLE IF NOT EXISTS public.ups_rate (
    weight NUMERIC PRIMARY KEY,
    freight NUMERIC,
    fsc NUMERIC,
    gst NUMERIC,
    total NUMERIC
);

-- Create index for better performance
CREATE INDEX IF NOT EXISTS idx_ups_rate_weight ON public.ups_rate(weight);

-- Add comments for documentation
COMMENT ON TABLE public.ups_rate IS 'Stores UPS shipping rates by weight';
COMMENT ON COLUMN public.ups_rate.weight IS 'Package weight in pounds (primary key)';
COMMENT ON COLUMN public.ups_rate.freight IS 'Base freight cost';
COMMENT ON COLUMN public.ups_rate.fsc IS 'Fuel surcharge';
COMMENT ON COLUMN public.ups_rate.gst IS 'Goods and services tax';
COMMENT ON COLUMN public.ups_rate.total IS 'Total shipping cost'; 