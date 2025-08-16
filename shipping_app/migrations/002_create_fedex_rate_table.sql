-- Migration: 002_create_fedex_rate_table.sql
-- Description: Create fedex_rate table for storing FedEx shipping rates
-- Created: 2025-01-27

-- Create fedex_rate table
CREATE TABLE IF NOT EXISTS public.fedex_rate (
    weight NUMERIC PRIMARY KEY,
    freight NUMERIC,
    fsc NUMERIC,
    gst NUMERIC,
    total NUMERIC
);

-- Create index for better performance
CREATE INDEX IF NOT EXISTS idx_fedex_rate_weight ON public.fedex_rate(weight);

-- Add comments for documentation
COMMENT ON TABLE public.fedex_rate IS 'Stores FedEx shipping rates by weight';
COMMENT ON COLUMN public.fedex_rate.weight IS 'Package weight in pounds (primary key)';
COMMENT ON COLUMN public.fedex_rate.freight IS 'Base freight cost';
COMMENT ON COLUMN public.fedex_rate.fsc IS 'Fuel surcharge';
COMMENT ON COLUMN public.fedex_rate.gst IS 'Goods and services tax';
COMMENT ON COLUMN public.fedex_rate.total IS 'Total shipping cost'; 