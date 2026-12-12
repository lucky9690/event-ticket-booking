from datetime import datetime, timedelta, timezone


def make_event(code: str, starts_in: timedelta) -> dict:
    """A stored event document that starts the given time from now."""
    return {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }


def test_logged_in_user_sees_an_upcoming_event(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    events = response.json()
    assert len(events) == 1
    assert events[0]["code"] == "EVT001"
    
    
def test_listing_events_requires_a_login(client):
    response = client.get("/api/events")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
    
    
def test_past_events_are_not_listed(client, db, user_headers):
    db.events.insert_one(make_event("PAST01", timedelta(days=-1)))
    db.events.insert_one(make_event("NEXT01", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["NEXT01"]   
    

def test_listed_event_dates_carry_a_timezone(client, db, user_headers):
    event = make_event("EVT001", timedelta(days=30))
    db.events.insert_one(event)

    response = client.get("/api/events", headers=user_headers)

    shown = datetime.fromisoformat(response.json()[0]["starts_at"])
    assert shown.tzinfo is not None
    assert abs(shown - event["starts_at"]) < timedelta(seconds=1)
         
         
def test_upcoming_events_are_listed_soonest_first(client, db, user_headers):
    db.events.insert_one(make_event("LATER1", timedelta(days=60)))
    db.events.insert_one(make_event("SOON01", timedelta(days=10)))
    db.events.insert_one(make_event("MID001", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    codes = [event["code"] for event in response.json()]
    assert codes == ["SOON01", "MID001", "LATER1"]         