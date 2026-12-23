-- Business question: Which source brings hires, not just applications?

SELECT source, COUNT(*) AS applications,
 ROUND(100.0*SUM(CASE WHEN stage='hired' THEN 1 ELSE 0 END)/COUNT(*),2) AS hire_rate_pct,
 SUM(CASE WHEN stage='hired' THEN 1 ELSE 0 END) AS hires
FROM applications GROUP BY source ORDER BY hire_rate_pct DESC;
