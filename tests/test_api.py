import pytest
from fastapi.testclient import TestClient

import api
from src.rebuild import rebuild


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db = str(tmp_path_factory.mktemp("apidb") / "t.duckdb")
    rebuild(db, small=True)
    import os
    os.environ["HIREWISE_DB"] = db
    yield TestClient(api.app)
    os.environ.pop("HIREWISE_DB", None)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["db_exists"] is True
    assert body["counts"] == {"candidates": 5000, "jobs": 500, "applications": 25000}


def test_funnel(client):
    r = client.get("/funnel")
    assert r.status_code == 200
    body = r.json()
    assert body["total_applications"] == 25000
    assert sum(s["applications"] for s in body["all_stages"]) == 25000
    assert body["hires"] > 0 and 0 < body["hire_rate_pct"] < 100
    assert [s["stage"] for s in body["active_stages"]] == [
        "applied", "screened", "interview", "offer", "hired"]


def test_time_to_hire(client):
    r = client.get("/time-to-hire")
    assert r.status_code == 200
    rows = r.json()["by_department"]
    assert len(rows) == 6
    assert all(0 < row["median_days"] <= row["p90_days"] for row in rows)


def test_skill_gap(client):
    r = client.get("/skill-gap")
    assert r.status_code == 200
    rows = r.json()["skills_scarcest_first"]
    assert len(rows) == 20
    ratios = [row["supply_per_job"] for row in rows]
    assert ratios == sorted(ratios)


def test_source_effectiveness(client):
    r = client.get("/source-effectiveness")
    assert r.status_code == 200
    rows = r.json()["by_source"]
    assert {row["source"] for row in rows} == {
        "LinkedIn", "Referral", "Job Board", "Company Site", "Agency"}
    assert sum(row["applications"] for row in rows) == 25000
