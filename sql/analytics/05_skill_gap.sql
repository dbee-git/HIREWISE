-- Business question: Skill demand vs supply gap

WITH demand AS (SELECT skill_id, COUNT(*) AS jobs_requiring FROM job_skills WHERE required GROUP BY 1),
supply AS (SELECT skill_id, COUNT(*) AS candidates_with FROM candidate_skills WHERE proficiency>=3 GROUP BY 1)
SELECT s.name, s.category, d.jobs_requiring, COALESCE(sup.candidates_with,0) AS candidates_with,
 ROUND(1.0*COALESCE(sup.candidates_with,0)/d.jobs_requiring,2) AS supply_per_job
FROM demand d JOIN skills s ON s.skill_id=d.skill_id
LEFT JOIN supply sup ON sup.skill_id=d.skill_id
ORDER BY supply_per_job ASC LIMIT 20;
