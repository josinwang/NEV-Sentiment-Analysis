-- 1. 先计算所有品牌的基础数据，并截取总声量 (total) 前 3 的品牌
WITH TopBrands AS (
    SELECT brand
    FROM lab_comments_asa
    WHERE seed = 12
    GROUP BY brand
    ORDER BY COUNT(*) DESC
    LIMIT 3
)
-- 2. 从上面过滤好的 3 个品牌中，按负向率重新排序输出
SELECT
    DATE_TRUNC('week', post_ts) AS week,
    brand,
    COUNT(*) AS counts
FROM lab_comments_asa AS lca
INNER JOIN raw_comments_cl AS rcc
    ON lca.comment_id = rcc.comment_id
    AND lca.video_id = rcc.video_id
WHERE seed = 12
  AND brand IN (SELECT brand FROM TopBrands)
GROUP BY week, brand
ORDER BY week, counts DESC;