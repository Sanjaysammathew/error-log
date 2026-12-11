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


def test_employee_ticket_list_is_paginated(client, employee_headers):
    create_ticket(client, employee_headers)

    response = client.get("/tickets/my?page=1&size=5", headers=employee_headers)

    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["page"], body["size"]) == (1, 1, 5)
    assert len(body["items"]) == 1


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


def test_invalid_status_transition_returns_400(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/{ticket['id']}/status",
        json={"status": "closed"},
        headers=admin_headers,
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Cannot change a ticket from open to closed"}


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
