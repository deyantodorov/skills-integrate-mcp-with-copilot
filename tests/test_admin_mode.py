import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app import app


client = TestClient(app)


def test_activity_list_is_public():
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_teacher_login_and_logout():
    login_response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )

    assert login_response.status_code == 200
    token = login_response.json()["token"]

    status_response = client.get(
        "/auth/status",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert status_response.json()["authenticated"] is True

    logout_response = client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout_response.status_code == 200

    status_response = client.get(
        "/auth/status",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert status_response.json()["authenticated"] is False


def test_signup_requires_teacher_login():
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Login required"


def test_teacher_can_register_and_unregister_student():
    login_response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    token = login_response.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    email = "test.student@mergington.edu"

    signup_response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": email},
        headers=headers,
    )
    assert signup_response.status_code == 200

    unregister_response = client.delete(
        "/activities/Chess%20Club/unregister",
        params={"email": email},
        headers=headers,
    )
    assert unregister_response.status_code == 200
