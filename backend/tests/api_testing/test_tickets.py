from datetime import datetime, timedelta, timezone

import pytest

from app.models.error_ticket import ErrorTickets


def create_ticket(client, employee_headers, title="Printer not working"):
    response = client.post(
        "/tickets",
        json={
            "title": title,
            "description": "Printer is not responding",
            "priority": "medium",
        },
        headers=employee_headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_employee_creates_open_ticket_assigned_to_admin(
    client, employee_headers
):
    ticket = create_ticket(client, employee_headers)

    assert ticket["status"] == "open"
    assert ticket["created_by_id"] == 2
    assert ticket["assigned_admin_id"] == 1
    assert ticket["last_activity_type"] == "ticket_created"
    assert ticket["last_activity_by_id"] == 2
    assert ticket["has_unread"] is False


def test_employee_ticket_list_is_paginated(client, employee_headers):
    create_ticket(client, employee_headers)

    response = client.get("/tickets/my?page=1&size=5", headers=employee_headers)

    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["page"], body["size"]) == (1, 1, 5)
    assert len(body["items"]) == 1


def test_overdue_filter_is_applied_to_employee_list(client, employee_headers):
    create_ticket(client, employee_headers)

    response = client.get(
        "/tickets/my?page=1&size=10&overdue=true",
        headers=employee_headers,
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


def test_admin_cannot_delete_ticket_image(client, admin_headers, employee_headers):
    ticket = create_ticket(client, employee_headers)

    response = client.delete(
        f"/tickets/{ticket['id']}/image",
        headers=admin_headers,
    )

    assert response.status_code == 403


def test_unread_activity_is_role_scoped_and_seen_does_not_change_updated_at(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    admin_list = client.get("/tickets", headers=admin_headers)
    assert admin_list.status_code == 200
    listed_ticket = admin_list.json()["items"][0]
    assert listed_ticket["has_unread"] is True
    assert listed_ticket["last_activity_type"] == "ticket_created"
    assert listed_ticket["last_activity_by"]["username"] == "employee"

    unread_count = client.get("/tickets/unread-count", headers=admin_headers)
    assert unread_count.status_code == 200
    assert unread_count.json() == {"count": 1}

    before_seen = client.get(
        f"/tickets/{ticket['id']}", headers=admin_headers
    ).json()["updated_at"]
    seen_response = client.post(
        f"/tickets/{ticket['id']}/seen", headers=admin_headers
    )
    assert seen_response.status_code == 204
    after_seen = client.get(
        f"/tickets/{ticket['id']}", headers=admin_headers
    ).json()
    assert after_seen["updated_at"] == before_seen
    assert after_seen["has_unread"] is False
    assert client.get(
        "/tickets/unread-count", headers=admin_headers
    ).json() == {"count": 0}

    remark_response = client.post(
        f"/tickets/{ticket['id']}/remarks",
        json={"remark": "Working on this now."},
        headers=admin_headers,
    )
    assert remark_response.status_code == 201
    employee_list = client.get("/tickets/my", headers=employee_headers)
    assert employee_list.status_code == 200
    updated_ticket = employee_list.json()["items"][0]
    assert updated_ticket["has_unread"] is True
    assert updated_ticket["last_activity_type"] == "remark_added"
    assert updated_ticket["last_activity_by"]["role"] == "admin"
    assert client.get(
        "/tickets/unread-count", headers=employee_headers
    ).json() == {"count": 1}

    assert client.post(
        f"/tickets/{ticket['id']}/seen", headers=employee_headers
    ).status_code == 204
    assert client.get(
        "/tickets/unread-count", headers=employee_headers
    ).json() == {"count": 0}


def test_ticket_lists_sort_by_latest_activity(
    client, employee_headers, admin_headers
):
    first_ticket = create_ticket(client, employee_headers, "First ticket")
    second_ticket = create_ticket(client, employee_headers, "Second ticket")

    remark_response = client.post(
        f"/tickets/{first_ticket['id']}/remarks",
        json={"remark": "This ticket has new activity."},
        headers=admin_headers,
    )
    assert remark_response.status_code == 201

    admin_items = client.get("/tickets", headers=admin_headers).json()["items"]
    employee_items = client.get(
        "/tickets/my", headers=employee_headers
    ).json()["items"]
    assert admin_items[0]["id"] == first_ticket["id"]
    assert employee_items[0]["id"] == first_ticket["id"]
    assert admin_items[1]["id"] == second_ticket["id"]


def test_admin_can_filter_tickets_by_status(
    client, employee_headers, admin_headers
):
    create_ticket(client, employee_headers)

    response = client.get(
        "/tickets?status=open&page=1&size=5",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["status"] == "open"


def test_employee_cannot_view_another_employees_ticket(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)
    user_response = client.post(
        "/users",
        json={
            "username": "otheremployee",
            "email": "other@example.com",
            "password": "Otherpass123",
            "role": "employee",
        },
        headers=admin_headers,
    )
    assert user_response.status_code == 201, user_response.text

    login_response = client.post(
        "/auth/login",
        data={"username": "otheremployee", "password": "Otherpass123"},
    )
    assert login_response.status_code == 200, login_response.text
    other_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    response = client.get(f"/tickets/{ticket['id']}", headers=other_headers)

    assert response.status_code == 404
    seen_response = client.post(
        f"/tickets/{ticket['id']}/seen", headers=other_headers
    )
    assert seen_response.status_code == 404


def test_invalid_status_transition_returns_409(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/{ticket['id']}/status",
        json={"status": "closed"},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Cannot change status from open to closed"}


def test_admin_can_update_ticket_fields(client, employee_headers, admin_headers):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/{ticket['id']}",
        json={"title": "Updated printer issue", "priority": "high"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated printer issue"
    assert response.json()["priority"] == "high"
    assert response.json()["status"] == "open"
    assert response.json()["last_activity_type"] == "ticket_edited"
    assert response.json()["last_activity_by"]["role"] == "admin"


def test_employee_edit_updates_activity_for_admin(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/my/{ticket['id']}",
        json={"title": "Updated by employee"},
        headers=employee_headers,
    )

    assert response.status_code == 200
    assert response.json()["last_activity_type"] == "ticket_edited"
    assert response.json()["last_activity_by_id"] == 2
    admin_list = client.get("/tickets", headers=admin_headers).json()["items"]
    assert admin_list[0]["has_unread"] is True


def test_due_date_extension_updates_activity(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.post(
        f"/tickets/{ticket['id']}/extend-due-date",
        json={"extra_days": 1, "reason": "Need more time"},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["last_activity_type"] == "due_date_extended"
    assert response.json()["last_activity_by_id"] == 1
    employee_list = client.get(
        "/tickets/my", headers=employee_headers
    ).json()["items"]
    assert employee_list[0]["has_unread"] is True


@pytest.mark.parametrize("due_offset_days", [-2, 8])
@pytest.mark.asyncio
async def test_due_date_extension_starts_from_later_of_now_or_current_due_date(
    client, employee_headers, admin_headers, db_session, due_offset_days
):
    ticket_data = create_ticket(client, employee_headers)
    ticket = await db_session.get(ErrorTickets, ticket_data["id"])
    original_due_date = datetime.now(timezone.utc) + timedelta(
        days=due_offset_days
    )
    ticket.due_date = original_due_date
    await db_session.commit()

    request_started = datetime.now(timezone.utc)
    response = client.post(
        f"/tickets/{ticket_data['id']}/extend-due-date",
        json={"extra_days": 2, "reason": "Need additional time"},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    actual_due_date = datetime.fromisoformat(response.json()["due_date"])
    expected_due_date = max(request_started, original_due_date) + timedelta(
        days=2
    )
    assert abs((actual_due_date - expected_due_date).total_seconds()) < 5


@pytest.mark.asyncio
async def test_due_date_extension_cannot_exceed_thirty_total_days(
    client, employee_headers, admin_headers, db_session
):
    ticket_data = create_ticket(client, employee_headers)
    ticket = await db_session.get(ErrorTickets, ticket_data["id"])
    ticket.extended_days = 29
    await db_session.commit()

    response = client.post(
        f"/tickets/{ticket_data['id']}/extend-due-date",
        json={"extra_days": 2, "reason": "Need additional time"},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A ticket can be extended by no more than 30 days in total"
    )


@pytest.mark.parametrize("due_offset_days", [-5, 5])
@pytest.mark.asyncio
async def test_priority_change_preserves_deadline_and_never_sets_it_in_the_past(
    client, employee_headers, admin_headers, db_session, due_offset_days
):
    ticket_data = create_ticket(client, employee_headers)
    ticket = await db_session.get(ErrorTickets, ticket_data["id"])
    ticket.created_at = datetime.now(timezone.utc) - timedelta(days=30)
    original_due_date = datetime.now(timezone.utc) + timedelta(
        days=due_offset_days
    )
    ticket.due_date = original_due_date
    ticket.extended_days = 4
    await db_session.commit()

    request_started = datetime.now(timezone.utc)
    response = client.patch(
        f"/tickets/{ticket_data['id']}",
        json={"priority": "high"},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    updated = response.json()
    actual_due_date = datetime.fromisoformat(updated["due_date"])
    assert updated["extended_days"] == 4
    assert actual_due_date >= request_started
    if due_offset_days > 0:
        assert actual_due_date >= original_due_date


@pytest.mark.asyncio
async def test_reopening_overdue_resolved_ticket_resets_due_date_and_history(
    client, employee_headers, admin_headers, db_session
):
    ticket_data = create_ticket(client, employee_headers)
    resolved = client.patch(
        f"/tickets/{ticket_data['id']}/status",
        json={"status": "resolved"},
        headers=admin_headers,
    )
    assert resolved.status_code == 200
    ticket = await db_session.get(ErrorTickets, ticket_data["id"])
    old_due_date = datetime.now(timezone.utc) - timedelta(days=2)
    ticket.due_date = old_due_date
    await db_session.commit()

    request_started = datetime.now(timezone.utc)
    response = client.patch(
        f"/tickets/{ticket_data['id']}/status",
        json={"status": "in_progress"},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    updated_due_date = datetime.fromisoformat(response.json()["due_date"])
    assert updated_due_date > request_started + timedelta(days=2, hours=23)
    history = client.get(
        f"/tickets/{ticket_data['id']}/history",
        headers=admin_headers,
    ).json()["items"]
    due_history = next(item for item in history if item["field_name"] == "due_date")
    assert due_history["previous_value"] == old_due_date.isoformat()
    assert datetime.fromisoformat(due_history["new_value"]) == updated_due_date


def test_status_change_records_unread_admin_activity_for_employee(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/{ticket['id']}/status",
        json={"status": "in_progress"},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    updated = response.json()
    assert updated["last_activity_type"] == "status_changed"
    assert updated["last_activity_by"]["role"] == "admin"
    employee_ticket = client.get(
        "/tickets/my", headers=employee_headers
    ).json()["items"][0]
    assert employee_ticket["has_unread"] is True
