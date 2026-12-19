-- Drop table if already exist
DROP TABLE IF EXISTS car_brands;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_brand_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_brand_id;

-- Create table for brands
CREATE TABLE car_brands (
    -- Key fields from sequence number
    -- CBID VARCHAR DEFAULT ('B' || lpad(CAST(nextval('seq_int_brand_id') AS VARCHAR), 5, '0')) PRIMARY KEY,
    CBID INTEGER DEFAULT nextval('seq_int_brand_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    source VARCHAR NOT NULL,                    -- Data source (DCD/QCZJ)
    brand_id VARCHAR NOT NULL,                  -- Unique ID from data source
    brand_name VARCHAR NOT NULL,                -- Brand name
    business_status VARCHAR,                    -- Business status
    on_sale_series_ct VARCHAR,                  -- On sales series count
    is_active BOOLEAN,                          -- Is active? (for video clean)
    reason VARCHAR,                             -- Reason for inactive
);

CHECKPOINT;