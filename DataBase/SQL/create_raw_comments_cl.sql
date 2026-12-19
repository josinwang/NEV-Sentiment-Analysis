-- Drop table if already exist
DROP TABLE IF EXISTS raw_comments_cl;

-- Create table for videos
CREATE TABLE raw_comments_cl (
    -- Key fields from sequence number
    CID VARCHAR PRIMARY KEY,
    -- General fields
    comment_id VARCHAR NOT NULL ,               -- Comment ID from platform
    video_id VARCHAR NOT NULL,                  -- Video ID from platform
    post_ts TIMESTAMP,                          -- Post time
    like_ct INTEGER,                            -- Like count
    username VARCHAR,                           -- Username
    comment VARCHAR NOT NULL,                   -- User comment
    is_top BOOLEAN,                             -- Top level comment
    is_noise BOOLEAN,                           -- Noise comment
    rules_hit VARCHAR,                          -- Rules hit for noise comment
    reason VARCHAR,                             -- Reason for rules hit
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,      -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP       -- Update time
);