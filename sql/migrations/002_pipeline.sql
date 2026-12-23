-- HIREWISE 002: hiring pipeline
CREATE TABLE applications (
  application_id INTEGER PRIMARY KEY,
  candidate_id INTEGER NOT NULL REFERENCES candidates(candidate_id),
  job_id INTEGER NOT NULL REFERENCES jobs(job_id),
  source VARCHAR NOT NULL CHECK (source IN ('LinkedIn','Referral','Job Board','Company Site','Agency')),
  applied_at DATE NOT NULL,
  stage VARCHAR NOT NULL CHECK (stage IN ('applied','screened','interview','offer','hired','rejected','withdrawn')),
  UNIQUE (candidate_id, job_id)
);
CREATE TABLE interviews (
  interview_id INTEGER PRIMARY KEY,
  application_id INTEGER NOT NULL REFERENCES applications(application_id),
  round INTEGER NOT NULL CHECK (round BETWEEN 1 AND 6),
  interviewed_at DATE NOT NULL,
  outcome VARCHAR NOT NULL CHECK (outcome IN ('pass','fail','pending'))
);
CREATE TABLE offers (
  offer_id INTEGER PRIMARY KEY,
  application_id INTEGER NOT NULL UNIQUE REFERENCES applications(application_id),
  offered_at DATE NOT NULL,
  salary_offered INTEGER NOT NULL CHECK (salary_offered > 0),
  accepted BOOLEAN
);
CREATE TABLE candidate_skills (
  candidate_id INTEGER NOT NULL REFERENCES candidates(candidate_id),
  skill_id INTEGER NOT NULL REFERENCES skills(skill_id),
  proficiency INTEGER NOT NULL CHECK (proficiency BETWEEN 1 AND 5),
  PRIMARY KEY (candidate_id, skill_id)
);
CREATE TABLE job_skills (
  job_id INTEGER NOT NULL REFERENCES jobs(job_id),
  skill_id INTEGER NOT NULL REFERENCES skills(skill_id),
  required BOOLEAN NOT NULL DEFAULT TRUE,
  PRIMARY KEY (job_id, skill_id)
);
