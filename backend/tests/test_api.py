import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Use isolated test SQLite database
TEST_DB = Path(__file__).resolve().parent / "test_pathveda.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app  # noqa: E402
from app.services.resume_parser import analyze_resume_text  # noqa: E402


@pytest.fixture(scope="module")
def client():
    if TEST_DB.exists():
        TEST_DB.unlink()
    with TestClient(app) as c:
        yield c
    if TEST_DB.exists():
        try:
            TEST_DB.unlink()
        except PermissionError:
            pass


def test_health_and_seeded_careers(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    careers = client.get("/api/careers")
    assert careers.status_code == 200
    assert len(careers.json()["careers"]) >= 10


def test_auth_assessment_ml_and_roadmap_flow(client):
    unauth = client.get("/api/students/me")
    assert unauth.status_code == 401

    reg = client.post(
        "/api/auth/register",
        json={
            "fullName": "Kunal Chakrawarti",
            "email": "kunal.test@lnct.ac.in",
            "password": "Password@123",
            "branch": "CSE - AI & ML",
            "semester": 6,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    assess = client.post(
        "/api/assessments",
        headers=headers,
        json={
            "domainFocus": "Artificial Intelligence & ML",
            "skillRatings": [
                {"name": "Python", "proficiency": 5},
                {"name": "Machine Learning", "proficiency": 5},
                {"name": "Scikit-learn", "proficiency": 4},
                {"name": "Deep Learning", "proficiency": 4},
                {"name": "Pandas", "proficiency": 4},
            ],
            "interests": ["Artificial Intelligence", "Machine Learning"],
            "aptitudeScores": {"analytical": 88, "coding": 85, "systemDesign": 72, "communication": 80, "mathStats": 84},
        },
    )
    assert assess.status_code == 201
    recs = assess.json()["recommendations"]
    assert len(recs) > 0
    assert recs[0]["careerRole"]["slug"] == "machine-learning-engineer"
    assert recs[0]["breakdown"]["tfidfSimilarity"] >= 0

    role_id = recs[0]["careerRole"]["id"]
    gap = client.get(f"/api/careers/{role_id}/skill-gap", headers=headers)
    assert gap.status_code == 200
    assert "readinessScore" in gap.json()["gap"]

    first_step = gap.json()["career"]["roadmapStages"][0]["steps"][0]["stepId"]
    toggle = client.post(
        "/api/students/me/roadmap-toggle",
        headers=headers,
        json={"roleId": role_id, "stepId": first_step},
    )
    assert toggle.status_code == 200
    assert first_step in toggle.json()["completedStepIds"]

    mentor = client.post(
        "/api/mentor/chat",
        headers=headers,
        json={"message": "Give me a 4-week study plan"},
    )
    assert mentor.status_code == 200
    assert "Week 1" in mentor.json()["reply"]


def test_resume_nlp_and_admin_rbac(client):
    sample = (
        "Harshita Nagwansh | harshita@lnct.ac.in | github.com/harshita\n"
        "B.Tech CSE-AIML, LNCT Bhopal, CGPA: 8.9\n"
        "Skills: Python, FastAPI, Machine Learning, Scikit-learn, React, SQL, Docker\n"
        "Projects: Built PathVeda AI recommendation system using TF-IDF achieving 93% relevance."
    )
    parsed = analyze_resume_text(sample, "resume.txt")
    assert "Python" in parsed["extractedSkills"]
    assert "FastAPI" in parsed["extractedSkills"]
    assert parsed["atsScore"] >= 65

    student_login = client.post("/api/auth/login", json={"email": "rishi@lnct.ac.in", "password": "Student@123"})
    assert student_login.status_code == 200
    st_headers = {"Authorization": f"Bearer {student_login.json()['token']}"}

    forbidden = client.get("/api/admin/analytics", headers=st_headers)
    assert forbidden.status_code == 403

    admin_login = client.post("/api/auth/login", json={"email": "admin@lnct.ac.in", "password": "Admin@123"})
    assert admin_login.status_code == 200
    ad_headers = {"Authorization": f"Bearer {admin_login.json()['token']}"}

    analytics = client.get("/api/admin/analytics", headers=ad_headers)
    assert analytics.status_code == 200
    assert analytics.json()["stats"]["totalRoles"] >= 10
