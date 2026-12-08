
import uuid


def create_authenticated_user(client):
    email = f"{uuid.uuid4().hex}@example.com"
    password = "SecureTestPassword123"

    registration = client.post(
        "/api/register",
        json={
            "email": email,
            "password": password
        }
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/login",
        json={
            "email": email,
            "password": password
        }
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    return {
        "email": email,
        "headers": {
            "Authorization": f"Bearer {token}"
        }
    }


def create_project(client, user):
    response = client.post(
        "/api/projects",
        headers=user["headers"],
        json={
            "title": "Private Project",
            "original_request": (
                "Build a private website with login functionality."
            )
        }
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_user_cannot_view_another_users_project(client):
    user_a = create_authenticated_user(client)
    user_b = create_authenticated_user(client)

    project_id = create_project(client, user_a)

    response = client.get(
        f"/api/projects/{project_id}",
        headers=user_b["headers"]
    )

    assert response.status_code == 404


def test_user_cannot_update_another_users_project(client):
    user_a = create_authenticated_user(client)
    user_b = create_authenticated_user(client)

    project_id = create_project(client, user_a)

    response = client.put(
        f"/api/projects/{project_id}",
        headers=user_b["headers"],
        json={"title": "Unauthorized Change"}
    )

    assert response.status_code == 404

    owner_response = client.get(
        f"/api/projects/{project_id}",
        headers=user_a["headers"]
    )

    assert owner_response.status_code == 200
    assert owner_response.json()["title"] == "Private Project"


def test_user_cannot_delete_another_users_project(client):
    user_a = create_authenticated_user(client)
    user_b = create_authenticated_user(client)

    project_id = create_project(client, user_a)

    response = client.delete(
        f"/api/projects/{project_id}",
        headers=user_b["headers"]
    )

    assert response.status_code == 404

    owner_response = client.get(
        f"/api/projects/{project_id}",
        headers=user_a["headers"]
    )

    assert owner_response.status_code == 200


def test_user_cannot_view_another_users_briefs(client):
    user_a = create_authenticated_user(client)
    user_b = create_authenticated_user(client)

    project_id = create_project(client, user_a)

    response = client.get(
        f"/api/projects/{project_id}/briefs",
        headers=user_b["headers"]
    )

    assert response.status_code == 404


def test_user_cannot_save_brief_to_another_users_project(client):
    user_a = create_authenticated_user(client)
    user_b = create_authenticated_user(client)

    project_id = create_project(client, user_a)

    brief_data = {
        "project_title": "Private Project",
        "project_overview": "A private website project.",
        "original_request": (
            "Build a private website with login functionality."
        ),
        "confirmed_scope": [],
        "unclear_requirements": [],
        "missing_information": [],
        "clarification_questions": [],
        "timeline": "To be confirmed",
        "responsibilities": "To be confirmed",
        "acceptance_criteria": ["To be confirmed"]
    }

    response = client.post(
        f"/api/projects/{project_id}/briefs",
        headers=user_b["headers"],
        json=brief_data
    )

    assert response.status_code == 404
