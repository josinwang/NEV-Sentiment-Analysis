-- Drop table if already exist
DROP TABLE IF EXISTS lab_comments_asa;

-- Create sequence number for table key
DROP SEQUENCE IF EXISTS seq_int_asa_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_asa_id;

-- Create table for brands
CREATE TABLE lab_comments_asa (
    -- Key fields from sequence number
    CAID INTEGER DEFAULT nextval('seq_int_asa_id') PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    seed VARCHAR NOT NULL,                      -- Set seed
    video_id VARCHAR NOT NULL,                  -- Video ID
    comment_id VARCHAR NOT NULL,                -- Comment ID
    llm_model VARCHAR NOT NULL,                 -- LLM Model
    brand VARCHAR,                              -- Car brand
    model VARCHAR,                              -- Car model
    aspect VARCHAR,                             -- Aspect
    sentiment VARCHAR,                          -- Sentiment
    evidence VARCHAR,                           -- Evidence
);

-- Commit
CHECKPOINT;