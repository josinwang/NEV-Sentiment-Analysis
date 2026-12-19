-- Select training data from DuckDB
SELECT *
    FROM (
        -- Select all data for datasets 42
        SELECT lcv.CVID, lcv.seed, lcv.video_id, ld.title,
               ld.description, ld.tags, lcv.comment_id, ld.comment,
               lcv.validity, lcv.invalid_reason
            FROM lab_comments_val as lcv
            INNER JOIN lab_datasets as ld
                    ON lcv.seed = ld.seed
                    AND lcv.video_id = ld.video_id
                    AND lcv.comment_id = ld.comment_id
            WHERE ld.seed = 42
    )
    -- Using samples with seed
    USING sample 20000 ROWS (reservoir, 42);