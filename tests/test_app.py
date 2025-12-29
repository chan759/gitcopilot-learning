import copy

from fastapi.testclient import TestClient

import src.app as app_module
from src.app import app


def client_with_reset():
    """Create a TestClient and ensure the in-memory `activities` is restored after use."""
    original = copy.deepcopy(app_module.activities)
    client = TestClient(app)
    try:
        yield client
    finally:
        app_module.activities.clear()
        app_module.activities.update(original)


def test_get_activities():
    for client in client_with_reset():
        response = client.get("/activities")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "Chess Club" in data


def test_signup_and_unregister():
    for client in client_with_reset():
        activity = "Chess Club"
        email = "pytest_user@example.com"

        # ensure not present
        resp = client.get("/activities")
        assert resp.status_code == 200
        assert email not in resp.json()[activity]["participants"]

        # signup
        r = client.post(f"/activities/{activity}/signup?email={email}")
        assert r.status_code == 200
        assert f"Signed up {email}" in r.json().get("message", "")

        # should now be present
        resp = client.get("/activities")
        assert email in resp.json()[activity]["participants"]

        # unregister
        r2 = client.post(f"/activities/{activity}/unregister?email={email}")
        assert r2.status_code == 200
        assert f"Unregistered {email}" in r2.json().get("message", "")

        # ensure removed
        resp = client.get("/activities")
        assert email not in resp.json()[activity]["participants"]


def test_signup_duplicate_fails():
    for client in client_with_reset():
        activity = "Chess Club"
        # michael is already in Chess Club per seed data
        existing = "michael@mergington.edu"
        r = client.post(f"/activities/{activity}/signup?email={existing}")
        assert r.status_code == 400


def test_unregister_not_found():
    for client in client_with_reset():
        activity = "Programming Class"
        email = "not_real@example.com"
        r = client.post(f"/activities/{activity}/unregister?email={email}")
        assert r.status_code == 404
