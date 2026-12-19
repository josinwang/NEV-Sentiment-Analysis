-- Drop table if already exist
DROP TABLE IF EXISTS car_alias;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_alias_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_alias_id;

-- Create table for brands
CREATE TABLE car_alias (
    -- Key fields from sequence number
    CAID INTEGER DEFAULT nextval('seq_int_alias_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    alias_type VARCHAR NOT NULL,                -- Alias type
    alias_name VARCHAR NOT NULL,                -- Alias name
    source_id VARCHAR NOT NULL,                 -- Source ID (Brand/Series)
    source_name VARCHAR NOT NULL,               -- Source Name (Group name)
);

CHECKPOINT;