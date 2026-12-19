-- Drop table if already exist
DROP TABLE IF EXISTS car_series;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_series_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_series_id;

-- Create table for brands
CREATE TABLE car_series (
    -- Key fields from sequence number
    -- CSID VARCHAR DEFAULT ('S' || lpad(CAST(nextval('seq_int_series_id') AS VARCHAR), 5, '0')) PRIMARY KEY,
    CSID INTEGER DEFAULT nextval('seq_int_series_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    series_id VARCHAR NOT NULL,                 -- Unique ID from data source
    series_name VARCHAR NOT NULL,               -- Series name
    brand_id VARCHAR NOT NULL,                  -- Brand ID
    sub_brand_id VARCHAR,                       -- Sub brand ID (Optional)
    sub_brand_name VARCHAR,                     -- Sub brand name (Optional)
    business_status VARCHAR,                    -- Business status
    dcd_score INTEGER,                          -- DCD score
    official_price VARCHAR                      -- Official price
);

CHECKPOINT;