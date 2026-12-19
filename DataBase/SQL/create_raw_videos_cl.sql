-- Drop table if already exist
DROP TABLE IF EXISTS raw_videos_cl;

-- Create table for videos
CREATE TABLE raw_videos_cl (
    -- Key fields from sequence number
    VID VARCHAR PRIMARY KEY,
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Update time
    -- General fields
    video_id VARCHAR NOT NULL,                  -- Video ID (from platform)
    title VARCHAR NOT NULL,                     -- Video title
    description VARCHAR,                        -- Video description
    author VARCHAR,                             -- Video author
    tags VARCHAR,                               -- Video tags
    platform VARCHAR,                           -- Video platform (Bilibili/TikTok)
    post_ts TIMESTAMP,                          -- Post date and time
    play_ct INTEGER,                            -- Play count
    like_ct INTEGER,                            -- Like count
    review_ct INTEGER,                          -- Review count
    danmu_ct INTEGER,                           -- Danmu count
    favor_ct INTEGER,                           -- Favorites count
    duration INTEGER,                           -- Video duration
    top_review_ct INTEGER,                      -- Top review count
    cl_review_ct INTEGER,                       -- Clean review count
    -- Fields for noise check
    is_noise BOOLEAN,                           -- Noise video
    rules_hit VARCHAR,                          -- Rules hit for noise comment
    reason VARCHAR,                             -- Reason for rules hit
    -- Fields for extension
    brands VARCHAR,                             -- Relevant brand words
    series VARCHAR,                             -- Relevant series words
);

CHECKPOINT;