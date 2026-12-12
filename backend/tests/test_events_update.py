from datetime import timedelta
from bson import ObjectId
from tests.helpers import make_event
from unittest.mock import patch

from fastapi.testclient import TestClient
from pymongo.collection import Collection

from app.database import ensure_indexes
from app.main import app

def test_normal_user_cannot_update_an_event(
    client, db, user_headers, event_payload
):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.put(
        f"/api/events/{event_id}", json=event_payload, headers=user_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    
    
def test_admin_can_update_an_event(client, db, admin_headers, event_payload):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    changes = {
        **event_payload,
        "name": "Jazz Night",
        "venue": "Lake Hall",
        "ticket_price": 650.0,
        "seats_available": 80,
    }

    response = client.put(
        f"/api/events/{event_id}", json=changes, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event_id)
    assert body["name"] == "Jazz Night"
    assert body["venue"] == "Lake Hall"
    assert body["ticket_price"] == 650.0
    assert body["seats_available"] == 80

    stored = db.events.find_one({"_id": event_id})
    assert stored["name"] == "Jazz Night"
    assert stored["venue"] == "Lake Hall"
    assert stored["ticket_price"] == 650.0
    assert stored["seats_available"] == 80    
    
    
def test_updating_a_missing_event_returns_404(client, admin_headers, event_payload):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.put(
        f"/api/events/{missing_id}", json=event_payload, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
    
    
def test_updating_with_a_malformed_id_returns_404(
    client, admin_headers, event_payload
):
    response = client.put(
        "/api/events/abc", json=event_payload, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found" 
    
  
def test_updating_to_a_code_another_event_uses_returns_409(
    client, db, admin_headers, event_payload
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10)))
    second_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id

    response = client.put(
        f"/api/events/{second_id}",
        json={**event_payload, "code": "EVT001"},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.find_one({"_id": second_id})["code"] == "EVT002"  
    
    
def test_duplicate_code_slipping_past_the_update_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one(make_event("EVT001", timedelta(days=10)))
    second_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        """Simulate the race: the event code check finds nothing."""
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        response = lenient_client.put(
            f"/api/events/{second_id}",
            json={**event_payload, "code": "EVT001"},
            headers=admin_headers,
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.find_one({"_id": second_id})["code"] == "EVT002"         