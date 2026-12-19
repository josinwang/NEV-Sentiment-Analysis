-- Drop table if already exist
DROP TABLE IF EXISTS lab_comments_val;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_val_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_val_id;

-- Create table for brands
CREATE TABLE lab_comments_val (
    -- Key fields from sequence number
    CVID INTEGER DEFAULT nextval('seq_int_val_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    seed VARCHAR NOT NULL,                      -- Set seed
    video_id VARCHAR NOT NULL,                  -- Video ID
    comment_id VARCHAR NOT NULL,                -- Comment ID
    llm_model VARCHAR NOT NULL,                 -- Model
    validity BOOLEAN,                           -- Validity
    invalid_reason VARCHAR,                     -- Invalid reason
    reasoning_content VARCHAR,                  -- LLM reasoning content
    valid_prob FLOAT,                           -- BERT valid prob
);

CHECKPOINT;