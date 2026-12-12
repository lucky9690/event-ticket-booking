from datetime import timedelta
import pytest
from tests.helpers import make_event
from bson import ObjectId
from tests.helpers import event_read_shows_seats, make_event


def test_user_can_book_tickets(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), ticket_price=500, seats_available=10)
    ).inserted_id
    me = client.get("/api/auth/me", headers=user_headers).json()

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 2}, headers=user_headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["event_id"] == str(event_id)
    assert body["user_id"] == me["id"]
    assert body["tickets"] == 2
    assert body["total_price"] == 1000.0
    assert body["status"] == "confirmed"
    assert body["booked_at"]
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8
    assert db.bookings.count_documents({}) == 1
    
    
    
def test_booking_more_tickets_than_seats_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 6}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 5
    assert db.bookings.count_documents({}) == 0
    
    
@pytest.mark.parametrize("bad_tickets", [0, -1, 1.5])
def test_booking_an_invalid_ticket_count_is_rejected(
    client, db, user_headers, bad_tickets
):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": bad_tickets},
        headers=user_headers,
    )

    assert response.status_code == 422
    assert db.events.find_one({"_id": event_id})["seats_available"] == 5
    assert db.bookings.count_documents({}) == 0    
    
    
    
def test_booking_exactly_the_remaining_seats_works(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 5}, headers=user_headers
    )

    assert response.status_code == 201
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 1


def test_booking_a_sold_out_event_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=0)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 0 
    
    

def test_booking_a_past_event_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=-1), seats_available=10)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10
    assert db.bookings.count_documents({}) == 0     
    
    
    
def test_booking_a_missing_event_returns_404(client, db, user_headers):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.post(
        f"/api/events/{missing_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
    assert db.bookings.count_documents({}) == 0   
    
    
    
    
def test_booking_with_a_malformed_event_id_returns_404(client, db, user_headers):
    response = client.post(
        "/api/events/abc/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
    assert db.bookings.count_documents({}) == 0       
    
    
    
    
    
def test_booking_the_last_seat_twice_does_not_oversell(client, db, user_headers):
    # The database has no seats left, but this request still reads an old copy
    # that shows 1 seat, as if another booking had just taken the last one.
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=0)
    ).inserted_id

    with event_read_shows_seats(1):
        response = client.post(
            f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 0    