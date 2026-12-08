
import uuid


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_user_registration(client):
    email = f"{uuid.uuid4().hex}@example.com"

    response = client.post(
        "/api/register",
        json={
            "email": email,
            "password": "Password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == email


def test_duplicate_registration(client):
    email = f"{uuid.uuid4().hex}@example.com"

    data = {
        "email": email,
        "password": "Password123"
    }

    first = client.post("/api/register", json=data)
    second = client.post("/api/register", json=data)

    assert first.status_code == 201
    assert second.status_code == 409


def test_login(client, registered_user):
    response = client.post(
        "/api/login",
        json={
            "email": registered_user["email"],
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_protected_endpoint(client):
    response = client.get("/api/projects")

    assert response.status_code == 401


def test_authenticated_user(client, registered_user):
    response = client.get(
        "/api/me",
        headers=registered_user["headers"]
    )

    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


def test_create_and_list_project(client, registered_user):
    headers = registered_user["headers"]

    create_response = client.post(
        "/api/projects",
        headers=headers,
        json={
            "title": "Automated Test Project",
            "original_request": (
                "Build a website with login functionality."
            )
        }
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    list_response = client.get(
        "/api/projects",
        headers=headers
    )

    assert list_response.status_code == 200

    project_ids = [
        project["id"] for project in list_response.json()
    ]

    assert project_id in project_ids


def test_generate_brief(client, registered_user):
    response = client.post(
        "/api/generate-brief",
        headers=registered_user["headers"],
        json={
            "project_title": "Website Project",
            "client_request": (
                "Build a modern website with a homepage "
                "and login functionality."
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["project_title"] == "Website Project"


def test_export_pdf(client, registered_user):
    brief = {
        "project_title": "PDF Test",
        "project_overview": "A test project.",
        "original_request": "Build a website with a homepage.",
        "confirmed_scope": [],
        "unclear_requirements": [],
        "missing_information": [],
        "clarification_questions": [],
        "timeline": "To be confirmed",
        "responsibilities": "To be confirmed",
        "acceptance_criteria": ["To be confirmed"]
    }

    response = client.post(
        "/api/export-pdf",
        headers=registered_user["headers"],
        json=brief
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
