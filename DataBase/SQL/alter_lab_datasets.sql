-- Alter table to add new column reason
ALTER TABLE lab_datasets ADD COLUMN proc_ds BOOLEAN;

-- Alter table to add new column reason
ALTER TABLE lab_datasets ADD COLUMN proc_bert BOOLEAN;

-- Alter table to add new column reason
ALTER TABLE lab_datasets ADD COLUMN proc_qw BOOLEAN;

-- Alter table to table and column name
ALTER TABLE data_sets RENAME TO lab_datasets;

-- Commit
CHECKPOINT;