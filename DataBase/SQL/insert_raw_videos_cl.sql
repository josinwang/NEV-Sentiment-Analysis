- Copy original data from raw table to clean table
INSERT INTO raw_videos_cl (
    VID, video_id, title, description, author, tags, platform, post_ts,
    play_ct, like_ct, review_ct, danmu_ct, favor_ct, duration, top_review_ct
)
SELECT VID,
       video_id,
       title,
       description,
       author,
       tags,
       platform,
       post_ts,
       play_ct,
       like_ct,
       review_ct,
       danmu_ct,
       favor_ct,
       duration,
       top_review_ct
FROM raw_videos
-- For existed CID do nothing
ON CONFLICT (VID) DO NOTHING;

CHECKPOINT;