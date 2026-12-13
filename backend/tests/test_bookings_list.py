from datetime import datetime, timedelta, timezone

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
    
    
    
    
def test_user_does_not_see_other_users_bookings(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    other = client.post(
        "/api/auth/register",
        json={"name": "Ravi", "email": "ravi@example.com", "password": "Secret123"},
    ).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id, tickets=1))
    db.bookings.insert_one(make_booking(other["id"], event_id, tickets=3))

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    bookings = response.json()
    assert [booking["tickets"] for booking in bookings] == [1]
    assert all(booking["user_id"] == me["id"] for booking in bookings)


def test_user_with_no_bookings_gets_an_empty_list(client, user_headers):
    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_listing_bookings_requires_a_login(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"    
    
    
    
    
def test_bookings_are_listed_newest_first(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    now = datetime.now(timezone.utc)
    # Saved in a mixed-up order: oldest, newest, then the one in between.
    for tickets, age in [(1, timedelta(days=3)), (2, timedelta(days=1)), (3, timedelta(days=2))]:
        db.bookings.insert_one(
            make_booking(me["id"], event_id, tickets=tickets, booked_at=now - age)
        )

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert [booking["tickets"] for booking in response.json()] == [2, 3, 1]    
    
    
    
def test_bookings_include_the_event_name_and_start_time(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event = make_event("EVT001", timedelta(days=10), name="Jazz Night")
    event_id = db.events.insert_one(event).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id))

    response = client.get("/api/bookings/me", headers=user_headers)

    booking = response.json()[0]
    assert booking["event_name"] == "Jazz Night"
    shown = datetime.fromisoformat(booking["event_starts_at"])
    assert abs(shown - event["starts_at"]) < timedelta(seconds=1)    