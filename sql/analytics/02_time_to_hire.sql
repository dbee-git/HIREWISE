-- Business question: How long does hiring take (median / p90 days)?

SELECT j.department, COUNT(*) AS hires,
 ROUND(AVG(o.offered_at - a.applied_at),1) AS avg_days,
 PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY o.offered_at - a.applied_at) AS median_days,
 ROUND(PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY o.offered_at - a.applied_at)::NUMERIC, 1) AS p90_days
FROM applications a JOIN jobs j ON j.job_id=a.job_id
JOIN offers o ON o.application_id=a.application_id
WHERE a.stage='hired' GROUP BY j.department ORDER BY median_days;
