-- Insert into comments validity table
INSERT INTO lab_comments_val (
    seed, video_id, comment_id, llm_model, validity, invalid_reason, reasoning_content
) SELECT seed,
         video_id,
         comment_id,
         llm_model,
         validity,
         invalid_reason,
         reasoning_content
  FROM df_comments_val