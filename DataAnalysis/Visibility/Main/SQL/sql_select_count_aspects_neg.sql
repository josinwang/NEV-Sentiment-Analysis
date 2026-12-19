-- Select negative counts of aspects
SELECT
    aspect,
    COUNT(*) AS total,
    SUM(CASE WHEN sentiment='负向' THEN 1 ELSE 0 END) AS neg,
    SUM(CASE WHEN sentiment='负向' THEN 1 ELSE 0 END)*1.0 / COUNT(*) AS neg_rate
FROM lab_comments_asa
WHERE seed = 12
    AND aspect <> '其他'
GROUP BY aspect
ORDER BY neg_rate desc;