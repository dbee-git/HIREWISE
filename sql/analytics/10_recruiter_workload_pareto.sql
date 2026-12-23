-- Business question: Recruiter workload + Pareto of companies by applications

WITH comp AS (SELECT c.name, COUNT(*) AS apps FROM applications a
 JOIN jobs j ON j.job_id=a.job_id JOIN companies c ON c.company_id=j.company_id GROUP BY 1)
SELECT name, apps,
 ROUND(100.0*SUM(apps) OVER (ORDER BY apps DESC)/SUM(apps) OVER (),1) AS cumulative_pct
FROM comp ORDER BY apps DESC LIMIT 20;
