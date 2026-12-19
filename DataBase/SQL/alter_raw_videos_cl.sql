-- Alter table column with new data type
ALTER TABLE raw_videos_cl ALTER COLUMN is_noise SET DATA TYPE BOOLEAN;

-- Check Points (Commit work)
CHECKPOINT;
