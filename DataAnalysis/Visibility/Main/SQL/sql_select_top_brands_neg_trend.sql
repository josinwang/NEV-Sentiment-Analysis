-- 第一步：先找出总声量（不分周）排名前 3 的品牌
WITH Top3Brands AS (
    SELECT brand
    FROM lab_comments_asa AS lca
    INNER JOIN raw_comments_cl AS rcc 
            ON lca.video_id = rcc.video_id 
           AND lca.comment_id = rcc.comment_id
    WHERE lca.seed = 12
    GROUP BY brand
    ORDER BY COUNT(*) DESC
    LIMIT 3
)

-- 第二步：计算这 3 个品牌按周的负向率趋势
SELECT 
    DATE_TRUNC('week', rcc.post_ts) AS week,
    lca.brand,
    COUNT(*) AS counts,
    SUM(CASE WHEN lca.sentiment = '负向' THEN 1 ELSE 0 END) AS neg_cnt,
    SUM(CASE WHEN lca.sentiment = '负向' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS neg_rate
FROM lab_comments_asa AS lca
INNER JOIN raw_comments_cl AS rcc
        ON lca.video_id = rcc.video_id
       AND lca.comment_id = rcc.comment_id
-- 核心调整：只保留在 Top 3 列表中的品牌
INNER JOIN Top3Brands AS t3 
        ON lca.brand = t3.brand
WHERE lca.seed = 12
GROUP BY week, lca.brand
ORDER BY week ASC, lca.brand; -- 建议加上按周升序排序，方便直接画趋势图