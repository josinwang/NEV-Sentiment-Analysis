-- Drop table if already exist
DROP TABLE IF EXISTS lab_datasets;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_set_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_set_id;

-- Create table for brands
CREATE TABLE lab_datasets (
    -- Key fields from sequence number
    DSID INTEGER DEFAULT nextval('seq_int_set_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    seed VARCHAR NOT NULL,                      -- Set seed
    video_id VARCHAR NOT NULL,                  -- Video ID
    title VARCHAR NOT NULL,                     -- Video title
    description VARCHAR,                        -- Video description
    tags VARCHAR,                               -- Video tags
    comment_id VARCHAR NOT NULL,                -- Comment ID
    comment VARCHAR NOT NULL,                   -- Comment
    proc_ds BOOLEAN,                            -- Process Deepseek
    proc_bert BOOLEAN,                          -- Process BERT
);

CHECKPOINT;