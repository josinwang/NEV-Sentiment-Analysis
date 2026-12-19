-- Insert into comments validity table
INSERT INTO lab_comments_val (
    seed, video_id, comment_id, llm_model, validity, valid_prob
) SELECT seed,
         video_id,
         comment_id,
         llm_model,
         validity,
         valid_prob
  FROM df_comments_val