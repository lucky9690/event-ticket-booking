from datetime import timedelta

from tests.helpers import make_event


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