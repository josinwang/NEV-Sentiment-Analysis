-- Insert into comments sentimental table
INSERT INTO lab_comments_asa (
    seed, video_id, comment_id, llm_model, brand, model, aspect, sentiment, evidence
)  SELECT seed,
          video_id,
          comment_id,
          llm_model,
          brand,
          model,
          aspect,
          sentiment,
          evidence
   FROM df_comments_asa