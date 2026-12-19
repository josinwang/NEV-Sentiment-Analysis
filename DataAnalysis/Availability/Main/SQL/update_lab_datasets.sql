-- Update processing indicator in datasets table
UPDATE lab_datasets as ds
    SET update_ts = current_timestamp,
        proc_bert = TRUE
    FROM df_datasets AS df
    WHERE ds.DSID = df.DSID