-- Delete data based on seed and period
DELETE FROM lab_comments_val AS lcv
    WHERE lcv.seed = 12;

CHECKPOINT;