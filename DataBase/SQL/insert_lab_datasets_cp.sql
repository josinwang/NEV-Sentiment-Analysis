-- Insert to datasets comparison table based on validity comparison
INSERT INTO lab_datasets_cp (
    seed, video_id, comment_id, source_model, target_model,
    validity_cp, validity_source, validity_target
)
-- Select validity comparison result
SELECT lcv1.seed, lcv1.video_id, lcv1.comment_id,
       lcv1.llm_model AS source_model, lcv2.llm_model AS target_model,
       CASE WHEN lcv1.validity = lcv2.validity THEN 'Y' ELSE 'N' END AS validity_cp,
       lcv1.validity as validity_source, lcv2.validity as validity_target
    FROM lab_comments_val AS lcv1
    INNER JOIN lab_comments_val AS lcv2
        ON lcv1.seed = lcv2.seed
        AND lcv1.video_id = lcv2.video_id
        AND lcv1.comment_id = lcv2.comment_id
    WHERE lcv1.seed = '42'
      AND lcv1.llm_model = 'DS'
      AND lcv2.llm_model = 'QW';