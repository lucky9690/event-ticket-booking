from datetime import timedelta

from tests.helpers import make_booking, make_event


def test_user_sees_their_own_booking(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id))

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    bookings = response.json()
    assert len(bookings) == 1
    assert bookings[0]["event_id"] == str(event_id)
    assert bookings[0]["user_id"] == me["id"]
    assert bookings[0]["tickets"] == 2
    assert bookings[0]["total_price"] == 1000.0
    assert bookings[0]["status"] == "confirmed"