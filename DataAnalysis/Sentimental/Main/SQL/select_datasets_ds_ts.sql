-- Select data from data set
SELECT DSID,
       seed,
       video_id,
       title,
       description,
       tags,
       comment_id,
       comment,
       proc_ds
    FROM lab_datasets
    WHERE seed = 42
        AND DSID = 4172
--       AND (proc_ds = FALSE OR proc_ds IS NULL)
    LIMIT 10;