-- Select count of sentiment
SELECT lca.brand, COUNT(*) as counts
    FROM lab_comments_asa as lca
    WHERE lca.seed = 12
    GROUP BY lca.brand
    ORDER BY counts desc
    LIMIT 10;