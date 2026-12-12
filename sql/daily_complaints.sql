-- Table: daily_complaints | Grain: one row per date and status.
CREATE OR REPLACE TABLE daily_complaints AS
SELECT
    CAST(registered_at AS DATE) AS complaint_date,
    status_normalized,
    COUNT(*) AS total_complaints,
    COUNT(closed_at) AS closed_complaints,
    COUNT(*) - COUNT(closed_at) AS open_or_unclosed_complaints
FROM fact_complaints
WHERE registered_at IS NOT NULL
GROUP BY
    CAST(registered_at AS DATE),
    status_normalized
ORDER BY
    complaint_date,
    status_normalized;
