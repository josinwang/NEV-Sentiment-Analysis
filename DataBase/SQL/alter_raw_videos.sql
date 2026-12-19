-- Alter table to rename to new name
ALTER TABLE raw_videos RENAME TO raw_videos_new;

-- Insert table data to new table
INSERT INTO raw_videos
SELECT * FROM raw_videos_new
WHERE import_ts < '2026-05-09'

-- Drop table once copied complete
DROP TABLE raw_videos_new;

-- Rename column name
ALTER TABLE raw_videos RENAME COLUMN review_cl TO top_review_ct;