-- Select count of sentiment
SELECT lcas.brand, lcas.aspect, COUNT(*) AS counts
FROM lab_comments_asa as lcas
INNER JOIN (SELECT lca.brand, COUNT(*) as counts
              FROM lab_comments_asa as lca
              WHERE lca.seed = 12
              GROUP BY lca.brand
              ORDER BY counts desc LIMIT 10
) AS bd
ON lcas.brand = bd.brand
AND lcas.seed = 12
WHERE lcas.aspect <> '其他'
GROUP BY lcas.brand, lcas.aspect;
