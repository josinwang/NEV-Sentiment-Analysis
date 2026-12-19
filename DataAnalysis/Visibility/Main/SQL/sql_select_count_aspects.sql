-- Select count of sentiment
SELECT lca.aspect, COUNT(*) as counts
    FROM lab_comments_asa as lca
    WHERE lca.seed = 12
      AND lca.aspect <> '其他'
    GROUP BY lca.aspect
    ORDER BY counts asc;