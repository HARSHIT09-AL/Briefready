
def test_project_rejects_empty_title(client, registered_user):
    response = client.post(
        "/api/projects",
        headers=registered_user["headers"],
        json={
            "title": "   ",
            "original_request": "Build a website with login."
        }
    )

    assert response.status_code == 422


def test_project_rejects_short_request(client, registered_user):
    response = client.post(
        "/api/projects",
        headers=registered_user["headers"],
        json={
            "title": "Test Project",
            "original_request": "Short"
        }
    )

    assert response.status_code == 422


def test_project_rejects_extra_fields(client, registered_user):
    response = client.post(
        "/api/projects",
        headers=registered_user["headers"],
        json={
            "title": "Test Project",
            "original_request": "Build a website with login.",
            "unexpected_field": "not allowed"
        }
    )

    assert response.status_code == 422


def test_project_rejects_oversized_title(client, registered_user):
    response = client.post(
        "/api/projects",
        headers=registered_user["headers"],
        json={
            "title": "A" * 256,
            "original_request": "Build a website with login."
        }
    )

    assert response.status_code == 422
