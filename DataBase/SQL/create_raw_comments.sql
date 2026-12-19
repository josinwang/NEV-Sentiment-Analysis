-- Drop table if already exist
DROP TABLE IF EXISTS raw_comments;

-- Create sequence number for table key
CREATE SEQUENCE IF NOT EXISTS seq_int_comment_id;

-- Create table for videos
CREATE TABLE raw_comments (
    -- Key fields from sequence number
    CID VARCHAR DEFAULT ('C-' || nextval('seq_int_comment_id')) PRIMARY KEY,
    -- General fields
    comment_id VARCHAR NOT NULL ,               -- Comment ID from platform
    video_id VARCHAR NOT NULL,                  -- Video ID from platform
    post_ts TIMESTAMP,                          -- Post time
    like_ct INTEGER,                            -- Like count
    username VARCHAR,                           -- Username
    comment VARCHAR NOT NULL,                   -- User comment
    is_top BOOLEAN,                             -- Top level comment
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,      -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP       -- Update time
);