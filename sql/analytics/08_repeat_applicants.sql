-- Business question: Repeat applicants and their success

WITH per_cand AS (SELECT candidate_id, COUNT(*) AS apps,
 SUM(CASE WHEN stage='hired' THEN 1 ELSE 0 END) AS hires FROM applications GROUP BY 1)
SELECT CASE WHEN apps=1 THEN '1' WHEN apps<=3 THEN '2-3' WHEN apps<=6 THEN '4-6' ELSE '7+' END AS bucket,
 COUNT(*) AS candidates, ROUND(AVG(apps),2) AS avg_apps,
 ROUND(100.0*SUM(CASE WHEN hires>0 THEN 1 ELSE 0 END)/COUNT(*),2) AS ever_hired_pct
FROM per_cand GROUP BY 1 ORDER BY 1;
