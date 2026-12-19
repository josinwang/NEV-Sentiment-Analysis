-- Select data from data set
SELECT ld.DSID,
       ld.seed,
       ld.video_id,
       ld.title,
       ld.description,
       ld.tags,
       ld.comment_id,
       ld.comment,
       ld.proc_ds
    FROM lab_datasets AS ld
    INNER JOIN lab_comments_val lcv
            ON ld.seed = lcv.seed
            AND ld.video_id = lcv.video_id
            AND ld.comment_id = lcv.comment_id
    WHERE ld.seed = 12
      AND lcv.validity = TRUE
      AND (proc_ds = FALSE OR proc_ds IS NULL)