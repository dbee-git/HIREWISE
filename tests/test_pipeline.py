import duckdb, pytest
from src.rebuild import rebuild

@pytest.fixture(scope="module")
def con(tmp_path_factory):
    db=str(tmp_path_factory.mktemp("db")/"t.duckdb")
    rebuild(db,small=True)
    return duckdb.connect(db,read_only=True)

def test_counts(con):
    assert con.execute("SELECT COUNT(*) FROM applications").fetchone()[0]==25000
    assert con.execute("SELECT COUNT(*) FROM candidates").fetchone()[0]==5000

def test_no_orphans(con):
    assert con.execute("""SELECT COUNT(*) FROM applications a LEFT JOIN jobs j
      ON j.job_id=a.job_id WHERE j.job_id IS NULL""").fetchone()[0]==0
    assert con.execute("""SELECT COUNT(*) FROM offers o LEFT JOIN applications a
      ON a.application_id=o.application_id WHERE a.application_id IS NULL""").fetchone()[0]==0

def test_constraints(con):
    assert con.execute("SELECT COUNT(*) FROM jobs WHERE salary_max<salary_min").fetchone()[0]==0
    assert con.execute("""SELECT COUNT(*) FROM (SELECT candidate_id,job_id,COUNT(*) c
      FROM applications GROUP BY 1,2 HAVING c>1)""").fetchone()[0]==0

def test_hired_have_offers(con):
    assert con.execute("""SELECT COUNT(*) FROM applications a LEFT JOIN offers o
      ON o.application_id=a.application_id WHERE a.stage='hired' AND o.offer_id IS NULL""").fetchone()[0]==0

def test_funnel_view(con):
    total=con.execute("SELECT SUM(applications) FROM mart_funnel").fetchone()[0]
    assert total==25000

def test_rebuild_idempotent(tmp_path):
    db=str(tmp_path/"x.duckdb"); a=rebuild(db,small=True); b=rebuild(db,small=True)
    assert a==b
