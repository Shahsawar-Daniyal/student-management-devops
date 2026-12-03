"""Automated tests for the Student Management System.

Each test runs against a fresh in-memory SQLite database, so tests do not
need PostgreSQL and can run inside GitHub Actions.
"""
import pytest

from app import create_app
from app.models import Student, db

SAMPLE = {
    "name": "Ali Khan",
    "roll_no": "02-131232-001",
    "email": "ali@example.com",
    "department": "Software Engineering",
    "semester": "7",
}


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def add(client, **overrides):
    return client.post("/students/add", data={**SAMPLE, **overrides},
                       follow_redirects=True)


# Test 1: health endpoint
def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


# Test 2: ADD a student
def test_add_student(client, app):
    res = add(client)
    assert res.status_code == 200
    assert b"added successfully" in res.data
    with app.app_context():
        assert Student.query.count() == 1


# Test 3: VIEW all students
def test_view_all_students(client):
    add(client)
    add(client, name="Sara Ahmed", roll_no="02-131232-002", email="sara@example.com")
    res = client.get("/")
    assert res.status_code == 200
    assert b"Ali Khan" in res.data and b"Sara Ahmed" in res.data
    assert len(client.get("/api/students").get_json()) == 2


# Test 4: UPDATE a student
def test_update_student(client, app):
    add(client)
    res = client.post("/students/1/edit",
                      data={**SAMPLE, "name": "Ali Raza", "semester": "8"},
                      follow_redirects=True)
    assert b"updated successfully" in res.data
    with app.app_context():
        student = db.session.get(Student, 1)
        assert student.name == "Ali Raza" and student.semester == 8


# Test 5: DELETE a student
def test_delete_student(client, app):
    add(client)
    res = client.post("/students/1/delete", follow_redirects=True)
    assert b"deleted" in res.data
    with app.app_context():
        assert Student.query.count() == 0


# Test 6: validation - missing fields and invalid semester are rejected
def test_invalid_input_rejected(client, app):
    res = add(client, name="", semester="12")
    assert res.status_code == 400
    assert b"Name is required" in res.data
    assert b"Semester must be a number from 1 to 8" in res.data
    with app.app_context():
        assert Student.query.count() == 0


# Test 7: duplicate roll numbers are rejected
def test_duplicate_roll_no_rejected(client, app):
    add(client)
    res = add(client, name="Another Student")
    assert res.status_code == 400
    assert b"already exists" in res.data
    with app.app_context():
        assert Student.query.count() == 1


# Test 8: editing or deleting a missing student returns 404
def test_missing_student_returns_404(client):
    assert client.get("/students/999/edit").status_code == 404
    assert client.post("/students/999/delete").status_code == 404


# Test 9: SEARCH students (feature added in version 1.1.0)
def test_search_students(client):
    add(client)
    add(client, name="Sara Ahmed", roll_no="02-131232-002", email="sara@example.com",
        department="Computer Science")
    res = client.get("/?q=sara")
    assert b"Sara Ahmed" in res.data and b"Ali Khan" not in res.data
    res = client.get("/?q=nobody")
    assert b"No students match" in res.data
