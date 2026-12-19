WITH comment_brands AS (
    SELECT
        comment_id,
        LIST_DISTINCT(LIST(brand)) AS brands
    FROM lab_comments_asa
    WHERE seed = 12
    GROUP BY comment_id
    HAVING COUNT(DISTINCT brand) > 1
),
expanded AS (
    SELECT
        comment_id,
        UNNEST(brands) AS brand
    FROM comment_brands
)
SELECT *
FROM (
    SELECT
        a.brand AS brand1,
        b.brand AS brand2,
        COUNT(*) AS weight
    FROM expanded a
    JOIN expanded b
        ON a.comment_id = b.comment_id
       AND a.brand < b.brand
    GROUP BY brand1, brand2
)
WHERE weight >= 2
ORDER BY weight DESC
LIMIT 100;