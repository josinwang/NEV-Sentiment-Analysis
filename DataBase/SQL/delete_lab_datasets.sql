-- Delete data based on seed and period
DELETE FROM lab_datasets AS ld
    WHERE EXISTS(
        SELECT 1 FROM raw_comments_cl AS ccl
            INNER JOIN raw_videos_cl AS vcl ON ccl.video_id = vcl.video_id
        WHERE ld.seed = 12
          AND ld.video_id = vcl.video_id
          AND ld.comment_id = ccl.comment_id
          AND vcl.post_ts >= '2025-01-01'
          AND vcl.post_ts < '2026-01-01'
          AND ccl.post_ts >= '2025-06-01'
          AND ccl.post_ts < '2026-08-01'
    )