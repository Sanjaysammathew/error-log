import pytest


# 1. Create user
def test_create_user(client, admin_headers):
    response = client.post(
        "/users",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "Test@123",
            "role": "employee",
        },
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"


# 2. Get all users
def test_list_users(client, admin_headers):
    response = client.get(
        "/users",
        params={"page": 1, "size": 10},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["page"] == 1
    assert response.json()["size"] == 10


# 3. Get user by ID
def test_get_user(client, admin_headers):
    create_response = client.post(
        "/users",
        json={
            "username": "anotheruser",
            "email": "another@example.com",
            "password": "Test@123",
            "role": "employee",
        },
        headers=admin_headers,
    )

    user_id = create_response.json()["id"]

    response = client.get(
        f"/users/{user_id}",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == user_id


# 4. Update user
def test_update_user(client, admin_headers):
    create_response = client.post(
        "/users",
        json={
            "username": "olduser",
            "email": "old@example.com",
            "password": "Test@123",
            "role": "employee",
        },
        headers=admin_headers,
    )

    user_id = create_response.json()["id"]

    response = client.patch(
        f"/users/{user_id}",
        json={
            "username": "updateduser",
            "email": "old@example.com",
            "role": "employee",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["username"] == "updateduser"


# 5. Deactivate then reactivate a user
def test_user_activation_lifecycle(client, admin_headers):
    create_response = client.post(
        "/users",
        json={
            "username": "activationuser",
            "email": "activation@example.com",
            "password": "Test@123",
            "role": "employee",
        },
        headers=admin_headers,
    )

    user_id = create_response.json()["id"]

    response = client.patch(
        f"/users/{user_id}/deactivate",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False

    response = client.patch(
        f"/users/{user_id}/activate",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is True


# 6. User updates use PATCH
def test_patch_user(client, admin_headers):
    create_response = client.post(
        "/users",
        json={
            "username": "patchuser",
            "email": "patch@example.com",
            "password": "Test@123",
            "role": "employee",
        },
        headers=admin_headers,
    )

    user_id = create_response.json()["id"]

    response = client.patch(
        f"/users/{user_id}",
        json={"username": "patcheduser"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["username"] == "patcheduser"


# 7. Unauthorized access
def test_list_users_without_token(client):
    response = client.get("/users")

    assert response.status_code in (401, 403)


# 8. Invalid pagination
def test_list_users_invalid_pagination(client, admin_headers):
    response = client.get(
        "/users?page=0",
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_current_user_profile(client):
    login_response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"},
    )
    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    response = client.get("/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["username"] == "admin"
    assert response.json()["email"] == "admin@example.com"


@pytest.mark.parametrize(
    ("username", "email"),
    [
        ("ADMIN", "new-username@example.com"),
        ("new_email_user", "ADMIN@EXAMPLE.COM"),
    ],
)
def test_create_rejects_case_insensitive_duplicate_username_or_email(
    client, admin_headers, username, email
):
    response = client.post(
        "/users",
        json={
            "username": username,
            "email": email,
            "password": "Test@123",
        },
        headers=admin_headers,
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("username", "ADMIN"),
        ("email", "ADMIN@EXAMPLE.COM"),
    ],
)
def test_edit_rejects_case_insensitive_duplicate_username_or_email(
    client, admin_headers, field, value
):
    created = client.post(
        "/users",
        json={
            "username": "editableuser",
            "email": "editable@example.com",
            "password": "Test@123",
        },
        headers=admin_headers,
    )
    assert created.status_code == 201

    response = client.patch(
        f"/users/{created.json()['id']}",
        json={field: value},
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_editing_username_case_does_not_conflict_with_same_user(
    client, admin_headers
):
    created = client.post(
        "/users",
        json={
            "username": "caseuser",
            "email": "caseuser@example.com",
            "password": "Test@123",
        },
        headers=admin_headers,
    )
    assert created.status_code == 201

    response = client.patch(
        f"/users/{created.json()['id']}",
        json={"username": "CaseUser"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["username"] == "CaseUser"
