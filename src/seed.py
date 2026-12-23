"""Seeded synthetic data generator. Deterministic (seed 42). Synthetic, labelled as such."""
import random
from datetime import date, timedelta

CITIES=["Bengaluru","Chennai","Hyderabad","Pune","Mumbai","Delhi","Remote"]
INDUSTRIES=["SaaS","Fintech","Healthtech","E-commerce","Edtech","Logistics","AI"]
DEPTS=["Engineering","Data","Product","Design","Sales","Operations"]
ROLES=["Software Engineer","Data Analyst","ML Engineer","Product Manager","Designer","Data Engineer"]
SKILLS=[("Python","Language"),("SQL","Data"),("Java","Language"),("JavaScript","Language"),
("React","Frontend"),("FastAPI","Backend"),("PostgreSQL","Data"),("Machine Learning","AI"),
("Deep Learning","AI"),("NLP","AI"),("Power BI","Data"),("Excel","Data"),("AWS","Cloud"),
("Docker","DevOps"),("Kubernetes","DevOps"),("Spark","Data"),("Kafka","Data"),
("TypeScript","Language"),("Node.js","Backend"),("Statistics","Data")]
FIRST=["Aarav","Diya","Kavin","Meera","Rohan","Priya","Arjun","Sneha","Vikram","Ananya","Karthik","Divya","Rahul","Isha","Manoj","Keerthi","Aditya","Nila","Surya","Revathi"]
LAST=["Sharma","Nair","Reddy","Iyer","Kumar","Patel","Rao","Menon","Singh","Das","Krishnan","Pillai","Verma","Joshi","Anand"]
SOURCES=["LinkedIn","Referral","Job Board","Company Site","Agency"]
SOURCE_W=[0.38,0.14,0.26,0.15,0.07]
# source quality: referral converts best (built into generator, findings will show it)
SOURCE_BOOST={"Referral":1.8,"Company Site":1.3,"LinkedIn":1.0,"Job Board":0.7,"Agency":0.85}

def generate(n_candidates=250000,n_companies=2000,n_jobs=25000,n_applications=1250000,seed=42):
    rng=random.Random(seed); start=date(2025,1,1)
    companies=[(i+1,f"Company{i+1:04d}",rng.choice(INDUSTRIES),rng.choice(CITIES),
                rng.choice(["1-50","51-200","201-1000","1000+"])) for i in range(n_companies)]
    recruiters=[(i+1,f"{rng.choice(FIRST)} {rng.choice(LAST)}",rng.randint(1,n_companies))
                for i in range(n_companies*2)]
    candidates=[]
    for i in range(n_candidates):
        name=f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        candidates.append((i+1,name,f"candidate{i+1}@example.com",rng.choice(CITIES),
            min(25,max(0,int(rng.gauss(4,3)))),rng.choice(ROLES),
            start+timedelta(days=rng.randint(0,330))))
    skills=[(i+1,n,c) for i,(n,c) in enumerate(SKILLS)]
    cand_skills=[]
    for cid in range(1,n_candidates+1):
        for sid in rng.sample(range(1,len(SKILLS)+1),rng.randint(3,7)):
            cand_skills.append((cid,sid,rng.randint(1,5)))
    jobs=[]; job_skills=[]
    for jid in range(1,n_jobs+1):
        base=rng.choice([600000,900000,1200000,1800000,2400000])
        jobs.append((jid,rng.randint(1,n_companies),rng.choice(ROLES),rng.choice(DEPTS),
            rng.choice(CITIES),base,base+rng.choice([200000,400000,800000]),
            start+timedelta(days=rng.randint(0,330)),
            rng.choices(["open","closed","filled"],[0.45,0.3,0.25])[0],
            rng.randint(1,len(recruiters))))
        for sid in rng.sample(range(1,len(SKILLS)+1),rng.randint(3,6)):
            job_skills.append((jid,sid,True))
    job_posted={j[0]:j[7] for j in jobs}; job_salary={j[0]:(j[5],j[6]) for j in jobs}
    applications=[]; interviews=[]; offers=[]; seen=set(); aid=0; iid=0; oid=0
    while aid<n_applications:
        cid=rng.randint(1,n_candidates); jid=rng.randint(1,n_jobs)
        if (cid,jid) in seen: continue
        seen.add((cid,jid)); aid+=1
        source=rng.choices(SOURCES,SOURCE_W)[0]
        applied=min(date(2025,12,20),job_posted[jid]+timedelta(days=rng.randint(0,45)))
        exp=candidates[cid-1][4]; p=min(0.85,(0.16+exp*0.012)*SOURCE_BOOST[source])
        r=rng.random()
        if r<p*0.10: stage="hired"
        elif r<p*0.16: stage="offer"
        elif r<p*0.45: stage="interview"
        elif r<p: stage="screened"
        elif r<0.93: stage="rejected"
        elif r<0.97: stage="withdrawn"
        else: stage="applied"
        applications.append((aid,cid,jid,source,applied,stage))
        if stage in ("interview","offer","hired"):
            for rnd in range(1,rng.randint(2,4)+1):
                iid+=1
                interviews.append((iid,aid,rnd,applied+timedelta(days=7*rnd+rng.randint(0,6)),
                                   "pass" if stage in ("offer","hired") or rnd<3 else "pending"))
        if stage in ("offer","hired"):
            oid+=1; lo,hi=job_salary[jid]
            offers.append((oid,aid,applied+timedelta(days=rng.randint(21,55)),
                           rng.randint(lo,hi), True if stage=="hired" else rng.random()<0.55))
    return dict(companies=companies,recruiters=recruiters,candidates=candidates,skills=skills,
        candidate_skills=cand_skills,jobs=jobs,job_skills=job_skills,
        applications=applications,interviews=interviews,offers=offers)
