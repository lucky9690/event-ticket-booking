from datetime import datetime
from unittest.mock import patch

from fastapi.testclient import TestClient
from pymongo.collection import Collection

from app.database import ensure_indexes
from app.main import app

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
    

def test_duplicate_event_code_slipping_past_the_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one({"code": event_payload["code"]})
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        """Simulate the race: the event code check finds nothing."""
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        response = lenient_client.post(
            "/api/events", json=event_payload, headers=admin_headers
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.count_documents({"code": event_payload["code"]}) == 1
    
    
def test_event_with_a_negative_price_is_rejected(
    client, db, admin_headers, event_payload
):
    event_payload["ticket_price"] = -5

    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 422
    assert db.events.count_documents({}) == 0     
    
   
def test_event_with_negative_seats_is_rejected(
    client, db, admin_headers, event_payload
):
    event_payload["seats_available"] = -1

    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 422
    assert db.events.count_documents({}) == 0       