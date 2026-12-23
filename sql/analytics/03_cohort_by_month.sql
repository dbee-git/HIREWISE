-- Business question: Application cohorts: do newer months convert better?

SELECT DATE_TRUNC('month', applied_at) AS cohort_month, COUNT(*) AS applications,
 SUM(CASE WHEN stage IN ('interview','offer','hired') THEN 1 ELSE 0 END) AS reached_interview,
 ROUND(100.0*SUM(CASE WHEN stage='hired' THEN 1 ELSE 0 END)/COUNT(*),2) AS hire_rate_pct
FROM applications GROUP BY 1 ORDER BY 1;
