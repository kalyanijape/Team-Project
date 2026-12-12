-- Table: fact_complaints | Grain: one row per complaint record.
CREATE OR REPLACE TABLE fact_complaints AS
SELECT
    TRIM(c.COMP_NO) AS complaint_id,
    d.category_id,
    TRIM(c.COMP_TYPE) AS comp_type_raw,
    COALESCE(NULLIF(TRIM(c.ZONE), ''), 'UNKNOWN') AS zone_raw,
    UPPER(TRIM(c.STATUS)) AS status_normalized,
    TRIM(c.SOURCE) AS source,
    TRIM(c.LOCALITY) AS locality,
    TRY_STRPTIME(TRIM(c.REG_DT), [
        '%d-%m-%Y %H:%M',
        '%Y-%m-%dT%H:%M:%S',
        '%d/%m/%y %I:%M %p'
    ]) AS registered_at,
    TRY_STRPTIME(NULLIF(TRIM(c.CLOSE_DT), ''), [
        '%d-%m-%Y %H:%M',
        '%Y-%m-%dT%H:%M:%S',
        '%d/%m/%y %I:%M %p'
    ]) AS closed_at
FROM complaints c
LEFT JOIN dim_category d
    ON TRIM(c.COMP_TYPE) = d.category_name;
