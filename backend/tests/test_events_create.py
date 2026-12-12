from datetime import datetime

def test_normal_user_cannot_create_an_event(client, user_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    
    
def test_admin_can_create_an_event(client, admin_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 201    
    
    
def test_created_event_is_returned_and_saved(
    client, db, admin_headers, event_payload
):
    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    for field in ("code", "name", "venue", "category", "ticket_price", "seats_available"):
        assert body[field] == event_payload[field]
    assert datetime.fromisoformat(body["starts_at"]) == datetime.fromisoformat(
        event_payload["starts_at"]
    )
    assert db.events.count_documents({"code": event_payload["code"]}) == 1    
    
    
def test_duplicate_event_code_is_rejected(client, db, admin_headers, event_payload):
    first = client.post("/api/events", json=event_payload, headers=admin_headers)
    second = client.post(
        "/api/events",
        json={**event_payload, "name": "A Different Show"},
        headers=admin_headers,
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Event code already exists"
    assert db.events.count_documents({"code": event_payload["code"]}) == 1    