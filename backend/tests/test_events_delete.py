from datetime import timedelta
from bson import ObjectId
from tests.helpers import make_event
from tests.helpers import make_booking, make_event


def test_normal_user_cannot_delete_an_event(client, db, user_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.delete(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    assert db.events.count_documents({"_id": event_id}) == 1
    
    
def test_admin_can_delete_an_event(client, db, admin_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    other_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert db.events.count_documents({"_id": event_id}) == 0
    assert db.events.count_documents({"_id": other_id}) == 1    
    
    
    
def test_deleting_a_missing_event_returns_404(client, admin_headers):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.delete(f"/api/events/{missing_id}", headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"   
    
    

def test_deleting_with_a_malformed_id_returns_404(client, admin_headers):
    response = client.delete("/api/events/abc", headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found" 
    
    
    
def test_deleting_an_event_with_bookings_is_rejected(client, db, admin_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(str(ObjectId()), event_id))

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has bookings and cannot be deleted"
    assert db.events.count_documents({"_id": event_id}) == 1    