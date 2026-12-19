-- Alter table to add new column reason
ALTER TABLE lab_comments_val ADD COLUMN reasoning_content VARCHAR;

-- Alter table to add new column probs
ALTER TABLE lab_comments_val ADD COLUMN valid_prob FLOAT;

-- Commit
CHECKPOINT;