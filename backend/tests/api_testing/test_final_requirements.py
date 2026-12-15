import pytest


def test_login_returns_access_token(client):
    response = client.post(
        "/auth/login",
        data={"username": "employee", "password": "employee123"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_admin_cannot_be_modified_via_user_api(client, admin_headers):
    update = client.patch(
        "/users/1",
        json={"username": "newadmin"},
        headers=admin_headers,
    )
    deactivate = client.patch("/users/1/deactivate", headers=admin_headers)
    activate = client.patch("/users/1/activate", headers=admin_headers)

    assert update.status_code == 403
    assert update.json()["detail"] == "Admin account cannot be modified"
    assert deactivate.status_code == 403
    assert activate.status_code == 403


def test_user_update_rejects_explicit_null(client, admin_headers):
    response = client.patch(
        "/users/2",
        json={"username": None},
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_user_creation_ignores_attempted_admin_role(client, admin_headers):
    response = client.post(
        "/users",
        json={
            "username": "notadmin",
            "email": "notadmin@example.com",
            "password": "Employee123",
            "role": "admin",
        },
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["role"] == "employee"
    updated = client.patch(
        f"/users/{response.json()['id']}",
        json={"role": "admin"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["role"] == "employee"


def test_deactivated_user_is_blocked(client, admin_headers):
    created = client.post(
        "/users",
        json={
            "username": "blockeduser",
            "email": "blocked@example.com",
            "password": "Blocked123",
            "role": "employee",
        },
        headers=admin_headers,
    )
    assert created.status_code == 201
    user_id = created.json()["id"]

    deactivated = client.patch(
        f"/users/{user_id}/deactivate",
        headers=admin_headers,
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    login = client.post(
        "/auth/login",
        data={"username": "blockeduser", "password": "Blocked123"},
    )
    assert login.status_code == 401

    protected = client.get(
        "/tickets/my",
        headers={
            "Authorization": f"Bearer {login.json().get('access_token', '')}"
        },
    )
    assert protected.status_code in (401, 403)


def test_employee_cannot_read_another_ticket(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "Private ticket",
            "description": "Only the creator should see this",
            "priority": "low",
        },
        headers=employee_headers,
    )
    assert created.status_code == 201
    ticket_id = created.json()["id"]

    other = client.post(
        "/users",
        json={
            "username": "privateemployee",
            "email": "private@example.com",
            "password": "Private123",
            "role": "employee",
        },
        headers=admin_headers,
    )
    assert other.status_code == 201

    login = client.post(
        "/auth/login",
        data={"username": "privateemployee", "password": "Private123"},
    )
    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    response = client.get(f"/tickets/{ticket_id}", headers=headers)
    assert response.status_code == 404


def test_invalid_status_transition_is_409(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "Transition ticket",
            "description": "Test transition",
            "priority": "medium",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    response = client.patch(
        f"/tickets/{ticket_id}/status",
        json={"status": "closed"},
        headers=admin_headers,
    )
    assert response.status_code == 409


def test_remark_rules(client, employee_headers, admin_headers):
    created = client.post(
        "/tickets",
        json={
            "title": "Remark ticket",
            "description": "Test remark rules",
            "priority": "high",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    own = client.post(
        f"/tickets/{ticket_id}/remarks",
        json={"remark": "Employee update"},
        headers=employee_headers,
    )
    assert own.status_code == 201

    admin = client.post(
        f"/tickets/{ticket_id}/remarks",
        json={"remark": "Administrator update"},
        headers=admin_headers,
    )
    assert admin.status_code == 201

    history = client.get(
        f"/tickets/{ticket_id}/history",
        headers=admin_headers,
    )
    assert history.status_code == 200
    remark_rows = [
        item for item in history.json()["items"]
        if item["action"] == "remark_added"
    ]
    assert len(remark_rows) == 2
    # Ticket history is returned newest-first, so the employee's remark is
    # the second entry after the administrator's later remark.
    assert remark_rows[-1]["new_value"] == "Employee update"


def test_history_previous_and_new_status_values(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "History ticket",
            "description": "Test history values",
            "priority": "medium",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    updated = client.patch(
        f"/tickets/{ticket_id}/status",
        json={"status": "in_progress"},
        headers=admin_headers,
    )
    assert updated.status_code == 200

    history = client.get(
        f"/tickets/{ticket_id}/history",
        headers=admin_headers,
    )
    status_rows = [
        item for item in history.json()["items"]
        if item["field_name"] == "status"
    ]
    assert len(status_rows) == 1
    assert status_rows[0]["previous_value"] == "open"
    assert status_rows[0]["new_value"] == "in_progress"


def test_resolved_ticket_can_be_reopened_to_in_progress(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "Reopen transition",
            "description": "Check resolved reopen",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]
    for next_status in ("resolved", "in_progress"):
        response = client.patch(
            f"/tickets/{ticket_id}/status",
            json={"status": next_status},
            headers=admin_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == next_status


def test_admin_is_notified_when_ticket_is_created(
    client, employee_headers, mock_email_service
):
    response = client.post(
        "/tickets",
        json={
            "title": "Notify admin",
            "description": "Check admin notification",
            "priority": "low",
        },
        headers=employee_headers,
    )

    assert response.status_code == 201
    mock_email_service.send_ticket_created_admin.assert_awaited_once()


def test_creator_active_filter_and_response_field(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "Creator state",
            "description": "Deactivated creator test",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]
    assert created.json()["creator_active"] is True

    client.patch("/users/2/deactivate", headers=admin_headers)

    response = client.get(
        "/tickets?creator_active=false",
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["id"] == ticket_id
    assert response.json()["items"][0]["creator_active"] is False


def test_closed_ticket_cannot_be_modified_or_commented(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "Closed ticket",
            "description": "Ensure closed tickets cannot change",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]
    for next_status in ("resolved", "closed"):
        response = client.patch(
            f"/tickets/{ticket_id}/status",
            json={"status": next_status},
            headers=admin_headers,
        )
        assert response.status_code == 200

    update = client.patch(
        f"/tickets/{ticket_id}",
        json={"title": "Change closed ticket"},
        headers=admin_headers,
    )
    remark = client.post(
        f"/tickets/{ticket_id}/remarks",
        json={"remark": "This should fail"},
        headers=employee_headers,
    )
    image = client.post(
        f"/tickets/{ticket_id}/image",
        files={"file": ("image.png", b"bad", "image/png")},
        headers=employee_headers,
    )

    for response, action in zip(
        (update, remark, image),
        ("edit ticket", "add remark", "upload image"),
        strict=True,
    ):
        assert response.status_code == 409
        assert response.json()["detail"] == (
            f"Cannot {action} when ticket is closed"
        )


@pytest.mark.parametrize(
    ("ticket_status", "can_add_remark"),
    [("open", True), ("in_progress", True), ("resolved", True), ("closed", False)],
)
def test_employee_modification_and_image_rules_by_status(
    client, employee_headers, admin_headers, ticket_status, can_add_remark
):
    created = client.post(
        "/tickets",
        json={
            "title": "Status rule ticket",
            "description": "Verify employee permissions by status",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]
    if ticket_status != "open":
        transitions = {
            "in_progress": ["in_progress"],
            "resolved": ["resolved"],
            "closed": ["resolved", "closed"],
        }[ticket_status]
        for status_value in transitions:
            response = client.patch(
                f"/tickets/{ticket_id}/status",
                json={"status": status_value},
                headers=admin_headers,
            )
            assert response.status_code == 200

    edit = client.patch(
        f"/tickets/my/{ticket_id}",
        json={"title": "Employee edit"},
        headers=employee_headers,
    )
    upload = client.post(
        f"/tickets/{ticket_id}/image",
        files={"file": ("image.png", b"not an image", "image/png")},
        headers=employee_headers,
    )
    remove = client.delete(
        f"/tickets/{ticket_id}/image", headers=employee_headers
    )

    if ticket_status == "open":
        assert edit.status_code == 200
        # Upload validation is reached only after the open-status permission check.
        assert upload.status_code == 400
        assert remove.status_code == 200
    else:
        for response, action in (
            (edit, "edit ticket"),
            (upload, "upload image"),
            (remove, "delete image"),
        ):
            assert response.status_code == 409
            assert response.json()["detail"] == (
                f"Cannot {action} when ticket is {ticket_status}"
            )

    remark = client.post(
        f"/tickets/{ticket_id}/remarks",
        json={"remark": "Status rule remark"},
        headers=employee_headers,
    )
    assert remark.status_code == (201 if can_add_remark else 409)


def test_empty_ticket_patch_does_not_change_timestamp_or_add_history(
    client, employee_headers, admin_headers
):
    created = client.post(
        "/tickets",
        json={
            "title": "No-op ticket",
            "description": "Empty update",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    updated = client.patch(
        f"/tickets/{ticket_id}",
        json={},
        headers=admin_headers,
    )
    history = client.get(
        f"/tickets/{ticket_id}/history",
        headers=admin_headers,
    )

    assert updated.status_code == 200
    assert updated.json()["updated_at"] == created.json()["updated_at"]
    assert history.json()["total"] == 1


def test_closed_email_is_skipped_when_creator_is_inactive(
    client, employee_headers, admin_headers, mock_email_service
):
    created = client.post(
        "/tickets",
        json={
            "title": "Inactive creator",
            "description": "No close notification",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]
    client.patch("/users/2/deactivate", headers=admin_headers)
    for next_status in ("resolved", "closed"):
        response = client.patch(
            f"/tickets/{ticket_id}/status",
            json={"status": next_status},
            headers=admin_headers,
        )
        assert response.status_code == 200

    mock_email_service.send_ticket_closed.assert_not_awaited()


def test_ticket_update_explicit_null_is_422(client, employee_headers, admin_headers):
    created = client.post(
        "/tickets",
        json={
            "title": "Null validation",
            "description": "Check explicit null",
            "priority": "low",
        },
        headers=employee_headers,
    )
    response = client.patch(
        f"/tickets/{created.json()['id']}",
        json={"title": None},
        headers=admin_headers,
    )
    assert response.status_code == 422


def test_image_rejects_bad_type(client, employee_headers):
    created = client.post(
        "/tickets",
        json={
            "title": "Image ticket",
            "description": "Test image validation",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    response = client.post(
        f"/tickets/{ticket_id}/image",
        files={"file": ("bad.txt", b"not an image", "text/plain")},
        headers=employee_headers,
    )
    assert response.status_code == 400


def test_image_rejects_more_than_2_mb(client, employee_headers):
    created = client.post(
        "/tickets",
        json={
            "title": "Large image ticket",
            "description": "Test image size",
            "priority": "low",
        },
        headers=employee_headers,
    )
    ticket_id = created.json()["id"]

    response = client.post(
        f"/tickets/{ticket_id}/image",
        files={
            "file": (
                "large.jpg",
                b"x" * (2 * 1024 * 1024 + 1),
                "image/jpeg",
            )
        },
        headers=employee_headers,
    )
    assert response.status_code == 413
