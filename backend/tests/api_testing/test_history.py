def create_ticket(client, employee_headers):
    response = client.post(
        "/tickets",
        json={
            "title": "Printer not working",
            "description": "Printer is not responding",
            "priority": "medium",
        },
        headers=employee_headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_admin_get_ticket_history(client, employee_headers, admin_headers):
    ticket = create_ticket(client, employee_headers)

    response = client.get(
        f"/tickets/{ticket['id']}/history",
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["page"], body["size"]) == (1, 1, 10)
    assert body["items"][0]["action"] == "ticket_created"
    assert body["items"][0]["field_name"] is None


def test_employee_cannot_get_ticket_history(client, employee_headers):
    ticket = create_ticket(client, employee_headers)

    response = client.get(
        f"/tickets/{ticket['id']}/history",
        headers=employee_headers,
    )

    assert response.status_code == 403


def test_history_records_valid_status_transition(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)
    update_response = client.patch(
        f"/tickets/{ticket['id']}/status",
        json={"status": "in_progress"},
        headers=admin_headers,
    )
    assert update_response.status_code == 200

    response = client.get(
        f"/tickets/{ticket['id']}/history",
        headers=admin_headers,
    )

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 2
    assert items[0]["action"] == "field_updated"
    assert items[0]["field_name"] == "status"
    assert (items[0]["previous_value"], items[0]["new_value"]) == (
        "open",
        "in_progress",
    )


def test_history_returns_newest_entry_first(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)
    update_response = client.patch(
        f"/tickets/{ticket['id']}/status",
        json={"status": "in_progress"},
        headers=admin_headers,
    )
    assert update_response.status_code == 200

    response = client.get(
        f"/tickets/{ticket['id']}/history?page=1&size=1",
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["items"][0]["action"] == "field_updated"
    assert body["items"][0]["field_name"] == "status"


def test_missing_ticket_history_is_404(client, admin_headers):
    response = client.get("/tickets/9999/history", headers=admin_headers)
    assert response.status_code == 404


def test_history_requires_authentication(client):
    response = client.get("/tickets/1/history")
    assert response.status_code == 401


def test_field_update_creates_one_history_row_per_changed_field(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.patch(
        f"/tickets/{ticket['id']}",
        json={"title": "Updated printer issue", "priority": "high"},
        headers=admin_headers,
    )
    assert response.status_code == 200

    history = client.get(
        f"/tickets/{ticket['id']}/history",
        headers=admin_headers,
    )
    assert history.status_code == 200
    items = history.json()["items"]
    updated = [item for item in items if item["action"] == "field_updated"]
    assert {item["field_name"] for item in updated} == {
        "title", "priority", "due_date"
    }


def test_global_history_can_be_filtered_by_ticket(
    client, employee_headers, admin_headers
):
    ticket = create_ticket(client, employee_headers)

    response = client.get(
        f"/history?ticket_id={ticket['id']}",
        headers=admin_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["ticket_id"] == ticket["id"]
