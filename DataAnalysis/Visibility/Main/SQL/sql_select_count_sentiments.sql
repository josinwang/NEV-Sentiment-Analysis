-- Select count of sentiment
SELECT lca.sentiment, COUNT(*) as counts
    FROM lab_comments_asa as lca
    WHERE lca.seed = 12
    GROUP BY lca.sentiment