-- HIREWISE 001: core entities (portable PostgreSQL/DuckDB SQL)
CREATE TABLE companies (
  company_id INTEGER PRIMARY KEY,
  name VARCHAR NOT NULL UNIQUE,
  industry VARCHAR NOT NULL,
  city VARCHAR NOT NULL,
  size_band VARCHAR NOT NULL CHECK (size_band IN ('1-50','51-200','201-1000','1000+'))
);
CREATE TABLE candidates (
  candidate_id INTEGER PRIMARY KEY,
  full_name VARCHAR NOT NULL,
  email VARCHAR NOT NULL UNIQUE,
  city VARCHAR NOT NULL,
  years_experience INTEGER NOT NULL CHECK (years_experience BETWEEN 0 AND 40),
  current_title VARCHAR NOT NULL,
  created_at DATE NOT NULL
);
CREATE TABLE skills (
  skill_id INTEGER PRIMARY KEY,
  name VARCHAR NOT NULL UNIQUE,
  category VARCHAR NOT NULL
);
CREATE TABLE recruiters (
  recruiter_id INTEGER PRIMARY KEY,
  name VARCHAR NOT NULL,
  company_id INTEGER NOT NULL REFERENCES companies(company_id)
);
CREATE TABLE jobs (
  job_id INTEGER PRIMARY KEY,
  company_id INTEGER NOT NULL REFERENCES companies(company_id),
  title VARCHAR NOT NULL,
  department VARCHAR NOT NULL,
  city VARCHAR NOT NULL,
  salary_min INTEGER NOT NULL CHECK (salary_min > 0),
  salary_max INTEGER NOT NULL CHECK (salary_max >= salary_min),
  posted_at DATE NOT NULL,
  status VARCHAR NOT NULL CHECK (status IN ('open','closed','filled')),
  recruiter_id INTEGER REFERENCES recruiters(recruiter_id)
);
