-- Select dataset
SELECT ld.DSID, ld.seed, ld.video_id, ld.title, ld.description, ld.tags,
       ld.comment_id, ld.comment, ld.proc_bert
    FROM lab_datasets AS ld
    WHERE ld.seed = 12
      AND (ld.proc_ds = FALSE OR ld.proc_ds IS NULL)
      AND (ld.proc_bert = FALSE OR ld.proc_bert IS NULL)
    LIMIT 30000;