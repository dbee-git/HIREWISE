-- Business question: Window: top experienced applicants per job

SELECT * FROM (
 SELECT a.job_id, c.full_name, c.years_experience, a.stage,
  RANK() OVER (PARTITION BY a.job_id ORDER BY c.years_experience DESC) AS exp_rank
 FROM applications a JOIN candidates c ON c.candidate_id=a.candidate_id)
WHERE exp_rank<=3 ORDER BY job_id, exp_rank LIMIT 100;
