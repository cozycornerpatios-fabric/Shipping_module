-- Migration: 001_create_orders_table.sql
-- Description: Create orders table for storing package information
-- Created: 2025-01-27

-- Create orders table
CREATE TABLE IF NOT EXISTS public.orders (
    order_no BIGINT PRIMARY KEY,
    length NUMERIC,  -- in inches
    width NUMERIC,   -- in inches
    height NUMERIC,  -- in inches
    weight NUMERIC   -- actual weight in pounds
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_orders_weight ON public.orders(weight);
CREATE INDEX IF NOT EXISTS idx_orders_dimensions ON public.orders(length, width, height);

-- Add comments for documentation
COMMENT ON TABLE public.orders IS 'Stores package information including dimensions and weight';
COMMENT ON COLUMN public.orders.order_no IS 'Unique order number';
COMMENT ON COLUMN public.orders.length IS 'Package length in inches';
COMMENT ON COLUMN public.orders.width IS 'Package width in inches';
COMMENT ON COLUMN public.orders.height IS 'Package height in inches';
COMMENT ON COLUMN public.orders.weight IS 'Actual package weight in pounds'; 