-- Drop table if already exist
DROP TABLE IF EXISTS raw_videos;

-- Create sequence number for table key
CREATE SEQUENCE IF NOT EXISTS seq_int_video_id;

-- Create table for videos
CREATE TABLE raw_videos (
    -- Key fields from sequence number
    VID VARCHAR DEFAULT ('V-' || nextval('seq_int_video_id')) PRIMARY KEY,
    -- General fields
    video_id VARCHAR NOT NULL,                  -- 平台上的视频唯一ID (如 B站的 BV 号)
    title VARCHAR NOT NULL,                     -- Video title
    description VARCHAR,                        -- Video description
    author VARCHAR,                             -- Video author
    tags VARCHAR,                               -- Video tags
    platform VARCHAR,                           -- Video platform (Bilibili/TikTok)
    post_ts TIMESTAMP,                        -- Post date and time
    play_ct INTEGER,                            -- Play count
    like_ct INTEGER,                            -- Like count
    review_ct INTEGER,                          -- Review count
    danmu_ct INTEGER,                           -- Danmu count
    favor_ct INTEGER,                           -- Favorites count
    duration INTEGER,                           -- Video duration
    top_review_ct INTEGER,                      -- Top review count
    -- Timestamp fields
    import_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,    -- Import time
    update_ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP     -- Update time
);

CHECKPOINT;