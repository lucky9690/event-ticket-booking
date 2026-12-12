from datetime import datetime,timedelta, timezone
from tests.helpers import make_event
import pytest

def test_search_by_name_matches_part_of_the_name_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Jazz Evening"))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]
    
    
    
def test_search_treats_special_characters_literally(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Dr. Who Live"))

    response = client.get(
        "/api/events/search", params={"name": "."}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"] 
    

def test_search_by_venue_matches_part_of_the_venue_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), venue="City Arena"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), venue="Lake Hall"))

    response = client.get(
        "/api/events/search", params={"venue": "arena"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]      
    
    

def test_search_by_category_matches_the_whole_category_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), category="concert"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), category="sports"))

    response = client.get(
        "/api/events/search", params={"category": "CONCERT"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"] 
    
    
def test_search_by_category_does_not_match_part_of_a_category(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), category="concert"))

    response = client.get(
        "/api/events/search", params={"category": "con"}, headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []        
    
    
def test_search_by_price_range_returns_only_events_inside_it(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=100))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=500))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=900))

    response = client.get(
        "/api/events/search",
        params={"min_price": 200, "max_price": 600},
        headers=user_headers,
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"]
    
    
def test_price_range_includes_events_priced_exactly_on_the_edges(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=199))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=200))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=600))
    db.events.insert_one(make_event("EVT004", timedelta(days=40), ticket_price=601))

    response = client.get(
        "/api/events/search",
        params={"min_price": 200, "max_price": 600},
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == ["EVT002", "EVT003"]


@pytest.mark.parametrize(
    "params, expected_codes",
    [
        ({"min_price": 300}, ["EVT002", "EVT003"]),
        ({"max_price": 300}, ["EVT001"]),
    ],
)
def test_price_search_works_with_only_one_bound(
    client, db, user_headers, params, expected_codes
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=100))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=500))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=900))

    response = client.get("/api/events/search", params=params, headers=user_headers)

    assert [event["code"] for event in response.json()] == expected_codes


def test_a_max_price_of_zero_finds_only_free_events(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=0))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=100))

    response = client.get(
        "/api/events/search", params={"max_price": 0}, headers=user_headers
    )

    assert [event["code"] for event in response.json()] == ["EVT001"]    
    
    
def noon_in(days: int) -> datetime:
    """Noon UTC, the given number of days from today."""
    day = datetime.now(timezone.utc) + timedelta(days=days)
    return day.replace(hour=12, minute=0, second=0, microsecond=0)


def test_search_by_date_range_returns_only_events_inside_it(
    client, db, user_headers
):
    for code, days in [("EVT001", 10), ("EVT002", 15), ("EVT003", 20)]:
        db.events.insert_one(
            make_event(code, timedelta(days=days), starts_at=noon_in(days))
        )

    response = client.get(
        "/api/events/search",
        params={
            "date_from": noon_in(13).date().isoformat(),
            "date_to": noon_in(17).date().isoformat(),
        },
        headers=user_headers,
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"] 
    
    
    
    
def at(days: int, hour: int, minute: int = 0) -> datetime:
    """A moment on the day that is `days` from today, in UTC."""
    day = datetime.now(timezone.utc) + timedelta(days=days)
    return day.replace(hour=hour, minute=minute, second=0, microsecond=0)


def test_date_range_includes_the_first_and_last_day_entirely(
    client, db, user_headers
):
    starts = {
        "BEFORE": at(9, 23, 59),  # last minute of the day before the range
        "FIRST": at(10, 0, 0),  # very start of the first day
        "LAST": at(12, 23, 59),  # last minute of the last day
        "AFTER": at(13, 0, 0),  # very start of the day after the range
    }
    for code, starts_at in starts.items():
        db.events.insert_one(make_event(code, timedelta(0), starts_at=starts_at))

    response = client.get(
        "/api/events/search",
        params={
            "date_from": at(10, 12).date().isoformat(),
            "date_to": at(12, 12).date().isoformat(),
        },
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == ["FIRST", "LAST"]


@pytest.mark.parametrize(
    "param, day_offset, expected_codes",
    [
        ("date_from", 11, ["EVT002", "EVT003"]),
        ("date_to", 17, ["EVT001", "EVT002"]),
    ],
)
def test_date_search_works_with_only_one_bound(
    client, db, user_headers, param, day_offset, expected_codes
):
    for code, days in [("EVT001", 10), ("EVT002", 15), ("EVT003", 20)]:
        db.events.insert_one(
            make_event(code, timedelta(0), starts_at=at(days, 12))
        )

    response = client.get(
        "/api/events/search",
        params={param: at(day_offset, 12).date().isoformat()},
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == expected_codes   
    
    

def test_search_does_not_return_past_events(client, db, user_headers):
    db.events.insert_one(make_event("PAST01", timedelta(days=-1)))
    db.events.insert_one(make_event("NEXT01", timedelta(days=30)))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["NEXT01"]
    