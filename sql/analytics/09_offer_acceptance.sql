-- Business question: Offer acceptance by department

SELECT j.department, COUNT(*) AS offers,
 SUM(CASE WHEN o.accepted THEN 1 ELSE 0 END) AS accepted,
 ROUND(100.0*SUM(CASE WHEN o.accepted THEN 1 ELSE 0 END)/COUNT(*),1) AS acceptance_pct,
 ROUND(AVG(o.salary_offered)) AS avg_salary
FROM offers o JOIN applications a ON a.application_id=o.application_id
JOIN jobs j ON j.job_id=a.job_id WHERE o.accepted IS NOT NULL
GROUP BY j.department ORDER BY acceptance_pct DESC;
