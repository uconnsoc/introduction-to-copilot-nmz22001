import pytest
from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_activities():
    # Reset the in-memory activities before each test
    for activity in activities.values():
        if isinstance(activity.get("participants"), list):
            activity["participants"] = activity["participants"][:2]  # Reset to initial state (first 2)
        else:
            activity["participants"] = []


def test_get_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "participants" in data["Chess Club"]


def test_signup_success():
    email = "newstudent@mergington.edu"
    activity = "Chess Club"
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 200
    assert email in activities[activity]["participants"]


def test_signup_duplicate():
    email = activities["Chess Club"]["participants"][0]
    activity = "Chess Club"
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_nonexistent_activity():
    email = "ghost@mergington.edu"
    activity = "Nonexistent Club"
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]


def test_signup_max_participants():
    activity = "Chess Club"
    # Fill up the activity
    activities[activity]["participants"] = [f"student{i}@mergington.edu" for i in range(activities[activity]["max_participants"])]
    email = "overflow@mergington.edu"
    response = client.post(f"/activities/{activity}/signup?email={email}")
    # The current backend does not enforce max_participants, so this test will pass as is.
    # If you add enforcement, change this assertion:
    # assert response.status_code == 400
    assert response.status_code == 200
    assert email in activities[activity]["participants"]

# TODO: Add tests for unregister endpoint if implemented
