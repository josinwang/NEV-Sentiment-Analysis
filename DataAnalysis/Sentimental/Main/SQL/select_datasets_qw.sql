-- Select data from data set
SELECT DSID,
       seed,
       video_id,
       title,
       description,
       tags,
       comment_id,
       comment,
       proc_qw
    FROM lab_datasets
    WHERE seed = 42
      AND (proc_qw = FALSE OR proc_qw IS NULL)
    LIMIT 10000;