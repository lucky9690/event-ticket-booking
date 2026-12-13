from datetime import timedelta
from bson import ObjectId
from tests.helpers import make_booking, make_event


def test_user_can_cancel_their_own_booking(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(booking_id)
    assert body["status"] == "cancelled"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "cancelled"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10
    
    
    
def test_user_cannot_cancel_someone_elses_booking(client, db, user_headers):
    other = client.post(
        "/api/auth/register",
        json={"name": "Ravi", "email": "ravi@example.com", "password": "Secret123"},
    ).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(other["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "confirmed"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8    
    
    
    
    
def test_cancelling_a_booking_twice_is_rejected(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    first = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    second = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json()["detail"] == "Booking is already cancelled"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10    
    
    
def test_cancelling_a_booking_for_a_started_event_is_rejected(
    client, db, user_headers
):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=-1), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "confirmed"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8    
    
    
    
def test_cancelling_a_missing_booking_returns_404(client, user_headers):
    response = client.post(f"/api/bookings/{ObjectId()}/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_cancelling_with_a_malformed_booking_id_returns_404(client, user_headers):
    response = client.post("/api/bookings/abc/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"    