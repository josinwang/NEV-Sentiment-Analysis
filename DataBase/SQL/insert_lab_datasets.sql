-- Insert to datasets for overall data samples
INSERT INTO lab_datasets (seed, video_id, title, description, tags, comment_id, comment, proc_ds)
    -- Select using samples and seed
    SELECT 42, *, FALSE
        FROM (
            -- Select data set firstly
            SELECT vcl.video_id, vcl.title, vcl.description, vcl.tags, ccl.comment_id, ccl.comment
                FROM raw_comments_cl AS ccl
                    INNER JOIN raw_videos_cl AS vcl
                            ON ccl.video_id = vcl.video_id
                WHERE vcl.post_ts >= '2025-01-01'
                  AND vcl.post_ts < '2026-01-01'
                  AND vcl.is_noise = FALSE
                  AND ccl.is_noise = FALSE
    )
    -- Using sample based on seed
    USING sample 20000 ROWS (reservoir, 42);

-- Insert to datasets for monthly data samples
INSERT INTO lab_datasets (seed, video_id, title, description, tags, comment_id, comment, proc_ds)
    -- Select using samples and seed
    SELECT 12, *, FALSE
        FROM (
            -- Select data set firstly
            SELECT vcl.video_id, vcl.title, vcl.description, vcl.tags, ccl.comment_id, ccl.comment
                FROM raw_comments_cl AS ccl
                    INNER JOIN raw_videos_cl AS vcl ON ccl.video_id = vcl.video_id
                    LEFT JOIN lab_datasets as ld ON ccl.comment_id = ld.comment_id
                            AND vcl.video_id = ld.video_id AND ld.seed = 42
                WHERE vcl.post_ts >= '2025-01-01'
                  AND vcl.post_ts < '2026-01-01'
                  AND vcl.is_noise = FALSE
                  AND ccl.post_ts >= '2025-07-01'
                  AND ccl.post_ts < '2026-01-01'
                  AND ccl.is_noise = FALSE
                  AND ld.seed IS NULL
    )
    -- Using sample based on seed
    USING sample 60000 ROWS (reservoir, 12);

-- Commit
CHECKPOINT;