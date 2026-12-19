-- Select count of models
SELECT md.model_name as model, COUNT(*) as counts
FROM (SELECT lca.model,
             cs.series_name,
             COALESCE(cs.series_name, lca.model) AS model_name
      FROM lab_comments_asa as lca
               LEFT JOIN car_alias as ca
                         ON lca.model = ca.alias_name
                             AND ca.alias_type = 'S'
               LEFT JOIN car_series as cs
                         ON cs.series_id = ca.source_id
      WHERE lca.seed = 12
        AND lca.model IS NOT NULL) AS md
GROUP BY model_name
ORDER by counts desc
LIMIT 10;