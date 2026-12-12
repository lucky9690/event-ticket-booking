from datetime import timedelta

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