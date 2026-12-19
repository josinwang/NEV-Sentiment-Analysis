-- Alter table to add new column reason
ALTER TABLE raw_comments_cl ADD COLUMN reason VARCHAR;

-- Alter table to rename to new name
ALTER TABLE raw_comments_cl RENAME TO raw_comments_cl_new;

-- Alter table to change data type
ALTER TABLE raw_comments_cl ALTER COLUMN is_noise SET DATA TYPE BOOLEAN;
ALTER TABLE raw_comments_cl ALTER COLUMN is_top SET DATA TYPE BOOLEAN;

-- Drop table once copied complete
DROP TABLE raw_comments_cl_new;

CHECKPOINT;