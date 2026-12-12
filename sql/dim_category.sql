-- Table: dim_category | Grain: one row per unique complaint category.
CREATE OR REPLACE TABLE dim_category AS
SELECT DISTINCT
    ROW_NUMBER() OVER (ORDER BY TRIM(category)) AS category_id,
    TRIM(category) AS category_name
FROM complaints
WHERE category IS NOT NULL
  AND TRIM(category) <> '';
