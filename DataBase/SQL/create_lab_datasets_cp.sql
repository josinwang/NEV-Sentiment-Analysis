-- Drop table if already exist
DROP TABLE IF EXISTS lab_datasets_cp;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_cp_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_cp_id;

-- Create table for brands
CREATE TABLE lab_datasets_cp (
    -- Key fields from sequence number
    CPID INTEGER DEFAULT nextval('seq_int_cp_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    seed VARCHAR NOT NULL,                      -- Set seed
    video_id VARCHAR NOT NULL,                  -- Video ID
    comment_id VARCHAR NOT NULL,                -- Comment ID
    source_model VARCHAR NOT NULL,              -- Source Model
    target_model VARCHAR NOT NULL,              -- Target Model
    -- Compare result for validity
    validity_cp VARCHAR NOT NULL,               -- Compare for validity (Y/N)
    validity_source BOOLEAN,                    -- Compare result: Source validity
    validity_target BOOLEAN,                    -- Compare result: Target validity
    -- Compare result for sentiment
    sentiment_cp VARCHAR,                       -- Compare for sentiment analysis (Y/N/P)
    sentiment_source STRUCT(brand VARCHAR, model VARCHAR, aspect VARCHAR, sentiment VARCHAR)[],
    sentiment_target STRUCT(brand VARCHAR, model VARCHAR, aspect VARCHAR, sentiment VARCHAR)[],
    sentiment_common STRUCT(brand VARCHAR, model VARCHAR, aspect VARCHAR, sentiment VARCHAR)[],
    sentiment_source_only STRUCT(brand VARCHAR, model VARCHAR, aspect VARCHAR, sentiment VARCHAR)[],
    sentiment_target_only STRUCT(brand VARCHAR, model VARCHAR, aspect VARCHAR, sentiment VARCHAR)[]
);

CHECKPOINT;