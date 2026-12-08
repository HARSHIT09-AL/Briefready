
def test_complete_project_workflow(client, registered_user):
    headers = registered_user["headers"]

    # 1. Create a project
    project_response = client.post(
        "/api/projects",
        headers=headers,
        json={
            "title": "E-commerce Website",
            "original_request": (
                "Build an e-commerce website with user registration, "
                "product listings, shopping cart and online payments."
            )
        }
    )

    assert project_response.status_code == 201

    project_id = project_response.json()["id"]

    # 2. Generate a project brief
    brief_response = client.post(
        "/api/generate-brief",
        headers=headers,
        json={
            "project_title": "E-commerce Website",
            "client_request": (
                "Build an e-commerce website with user registration, "
                "product listings, shopping cart and online payments."
            )
        }
    )

    assert brief_response.status_code == 200

    generated_brief = brief_response.json()

    assert generated_brief["project_title"] == "E-commerce Website"

    # 3. Save the generated brief to the project
    save_response = client.post(
        f"/api/projects/{project_id}/briefs",
        headers=headers,
        json=generated_brief
    )

    assert save_response.status_code == 201

    saved_brief_id = save_response.json()["id"]

    # 4. Retrieve saved briefs
    retrieve_response = client.get(
        f"/api/projects/{project_id}/briefs",
        headers=headers
    )

    assert retrieve_response.status_code == 200

    saved_briefs = retrieve_response.json()

    assert len(saved_briefs) >= 1

    assert any(
        brief["id"] == saved_brief_id
        for brief in saved_briefs
    )

    # 5. Export the generated brief as PDF
    pdf_response = client.post(
        "/api/export-pdf",
        headers=headers,
        json=generated_brief
    )

    assert pdf_response.status_code == 200

    assert pdf_response.headers["content-type"] == "application/pdf"

    assert pdf_response.content.startswith(b"%PDF")

    print("\nComplete BriefReady workflow passed!")
