import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_client(monkeypatch):
    # Arrange
    test_activities = {
        "Chess Club": {
            "description": "Test activity",
            "schedule": "Fridays",
            "max_participants": 3,
            "participants": ["existing@mergington.edu"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)

    with TestClient(app_module.app) as client:
        yield client, test_activities


def test_get_activities_returns_activity_details():
    # Arrange
    client = TestClient(app_module.app)
    required_fields = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200

    activities = response.json()
    assert isinstance(activities, dict)
    assert activities

    for activity in activities.values():
        assert required_fields <= activity.keys()
        assert isinstance(activity["description"], str)
        assert isinstance(activity["schedule"], str)
        assert isinstance(activity["max_participants"], int)
        assert isinstance(activity["participants"], list)


def test_signup_adds_student_to_activity(activity_client):
    # Arrange
    client, _ = activity_client
    activity_name = "Chess Club"
    email = "new@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in activities_response.json()[activity_name]["participants"]


def test_unregister_removes_student_from_activity(activity_client):
    # Arrange
    client, test_activities = activity_client
    activity_name = "Chess Club"
    email = test_activities[activity_name]["participants"][0]

    # Act
    response = client.delete(f"/activities/{activity_name}/participants/{email}")
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity_name}"}
    assert email not in activities_response.json()[activity_name]["participants"]
    assert email not in test_activities[activity_name]["participants"]
