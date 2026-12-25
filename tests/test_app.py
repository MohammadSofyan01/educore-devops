from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"
    # assert 1 == 2  # Intentional failure for Scenario B (Failed Build)

def test_dashboard_loads():
    res = client.get("/")
    assert res.status_code == 200
    assert "Academic Analytics Dashboard" in res.text

def test_students_page_loads():
    res = client.get("/students")
    assert res.status_code == 200
    assert "Student Management" in res.text

def test_courses_page_loads():
    res = client.get("/courses")
    assert res.status_code == 200
    assert "Course Catalog" in res.text

def test_api_students_endpoint():
    res = client.get("/api/students")
    assert res.status_code == 200
    assert isinstance(res.json(), list)