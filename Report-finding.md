# CivicPulse Findings Report — June 2026

## Executive Summary
In June 2026, 2,903 complaints were recorded across KJSL, of which 2,369 (81.61%) are marked CLOSED and 534 (18.39%) remain unclosed (214 RESOLVED, 185 OPEN, and 135 IN PROGRESS). Leakage (878) and no-water issues (684) account for the majority of demand, while data-quality inconsistencies in dates, zones, and complaint labels need cleanup before final client sign-off.

## Key Metrics & Reproducing Query
- **Total Complaints:** 2,903
- **Closed Complaints:** 2,369 (81.61%)
- **Open / Unclosed Complaints:** 534 (18.39%)

```sql
SELECT
  COUNT(*) AS total_complaints,
  COUNT(*) FILTER (WHERE UPPER(TRIM(STATUS)) = 'CLOSED') AS closed_complaints,
  COUNT(*) FILTER (WHERE UPPER(TRIM(STATUS)) != 'CLOSED') AS open_or_unclosed_complaints
FROM read_csv_auto('KJSL_complaints_2026_06.csv', ALL_VARCHAR=TRUE);
