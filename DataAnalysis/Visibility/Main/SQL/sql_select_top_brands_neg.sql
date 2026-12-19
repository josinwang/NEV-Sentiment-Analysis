-- 1. 先计算所有品牌的基础数据，并截取总声量 (total) 前 20 的品牌
WITH TopBrands AS (
    SELECT
        brand,
        COUNT(*) AS total,
        SUM(CASE WHEN sentiment='负向' THEN 1 ELSE 0 END) AS neg,
        SUM(CASE WHEN sentiment='负向' THEN 1 ELSE 0 END)*1.0 / COUNT(*) AS neg_rate
    FROM lab_comments_asa
    WHERE seed = 12
    GROUP BY brand
    ORDER BY total DESC  -- 关键点：这里先按声量降序
    LIMIT 20             -- 关键点：截取声量最大的前 20 名
)
-- 2. 从上面过滤好的 20 个品牌中，按负向率重新排序输出
SELECT *
FROM TopBrands
ORDER BY neg_rate DESC;  -- 最终输出时，按负向率降序排列