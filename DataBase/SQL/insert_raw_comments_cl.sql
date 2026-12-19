-- Copy original data from raw table to clean table
INSERT INTO raw_comments_cl (CID, comment_id, video_id, post_ts, like_ct, username, comment, is_top)
SELECT CID,
       comment_id,
       video_id,
       post_ts,
       like_ct,
       username,
       comment,
       is_top
FROM raw_comments
-- For existed CID do nothing
ON CONFLICT (CID) DO NOTHING;