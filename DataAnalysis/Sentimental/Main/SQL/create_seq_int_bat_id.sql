-- Create Batch ID from sequence
-- DROP SEQUENCE IF EXISTS seq_int_bat_id;
CREATE SEQUENCE IF NOT EXISTS seq_int_bat_id;

-- Get next value
SELECT nextval('seq_int_bat_id')

-- Commit
CHECKPOINT;