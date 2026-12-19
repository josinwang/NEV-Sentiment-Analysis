-- Update clean review count in video cl table
UPDATE raw_videos_cl
    SET cl_review_ct = ccl.comment_count,
        update_ts = current_timestamp
    FROM (
        SELECT video_id, count(*) AS comment_count
            FROM main.raw_comments_cl
            WHERE is_noise = FALSE
            GROUP BY video_id
    ) AS ccl
    WHERE raw_videos_cl.video_id = ccl.video_id;

-- Update clean review count for null
UPDATE raw_videos_cl
    SET cl_review_ct = 0,
        update_ts = current_timestamp
    WHERE cl_review_ct IS NULL;