-- HIREWISE 003: indexes + analytics views (marts)
CREATE INDEX idx_applications_job ON applications(job_id);
CREATE INDEX idx_applications_candidate ON applications(candidate_id);
CREATE INDEX idx_applications_applied ON applications(applied_at);
CREATE INDEX idx_jobs_company ON jobs(company_id);
CREATE INDEX idx_interviews_app ON interviews(application_id);

CREATE VIEW mart_funnel AS
SELECT stage, COUNT(*) AS applications FROM applications GROUP BY stage;

CREATE VIEW mart_job_pipeline AS
SELECT j.job_id, j.title, c.name AS company, j.department, j.posted_at,
  COUNT(a.application_id) AS applications,
  SUM(CASE WHEN a.stage IN ('interview','offer','hired') THEN 1 ELSE 0 END) AS reached_interview,
  SUM(CASE WHEN a.stage='hired' THEN 1 ELSE 0 END) AS hires
FROM jobs j JOIN companies c ON c.company_id=j.company_id
LEFT JOIN applications a ON a.job_id=j.job_id
GROUP BY j.job_id, j.title, c.name, j.department, j.posted_at;
