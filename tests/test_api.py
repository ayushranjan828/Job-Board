import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_list_jobs_returns_seed_data():
    resp = client.get("/api/jobs")
    assert resp.status_code == 200
    jobs = resp.json()
    assert len(jobs) >= 10
    assert all("title" in j and "company" in j for j in jobs)


def test_filter_by_remote():
    resp = client.get("/api/jobs", params={"remote_only": True})
    assert resp.status_code == 200
    assert all(j["remote"] is True for j in resp.json())


def test_search_matches_title_or_company():
    resp = client.get("/api/jobs", params={"search": "engineer"})
    assert resp.status_code == 200
    assert len(resp.json()) > 0


def test_get_single_job():
    all_jobs = client.get("/api/jobs").json()
    job_id = all_jobs[0]["id"]
    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == job_id


def test_get_missing_job_404():
    resp = client.get("/api/jobs/999999")
    assert resp.status_code == 404


def test_create_job():
    payload = {
        "title": "Test Role",
        "company": "Test Co",
        "location": "Remote",
        "remote": True,
        "job_type": "Full-time",
        "tags": ["Testing"],
        "description": "A role created during automated tests.",
    }
    resp = client.post("/api/jobs", json=payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Test Role"
    assert body["status"] == "OPEN"
