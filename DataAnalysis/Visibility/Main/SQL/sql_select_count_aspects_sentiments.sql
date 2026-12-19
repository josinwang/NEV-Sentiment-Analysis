-- Select count of sentiment
SELECT lca.aspect, lca.sentiment, COUNT(*) as counts
    FROM lab_comments_asa as lca
    WHERE lca.seed = 12
      AND lca.aspect <> '其他'
    GROUP BY lca.aspect, lca.sentiment
