from datetime import timedelta

import pytest
from bson import ObjectId

from tests.helpers import make_event


def make_event_with_seats(db, seats: int):
    return db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=seats)
    ).inserted_id


def test_normal_user_cannot_add_seats(client, db, user_headers):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 5}, headers=user_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10


def test_admin_can_add_seats(client, db, admin_headers):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == str(event_id)
    assert response.json()["seats_available"] == 60
    assert db.events.find_one({"_id": event_id})["seats_available"] == 60


@pytest.mark.parametrize("bad_seats", [0, -5, 1.5])
def test_adding_an_invalid_number_of_seats_is_rejected(
    client, db, admin_headers, bad_seats
):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": bad_seats},
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10


def test_adding_seats_to_a_missing_event_returns_404(client, admin_headers):
    response = client.post(
        f"/api/events/{ObjectId()}/add-seats", json={"seats": 5}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_adding_seats_with_a_malformed_id_returns_404(client, admin_headers):
    response = client.post(
        "/api/events/abc/add-seats", json={"seats": 5}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_adding_seats_requires_a_login(client):
    response = client.post(
        "/api/events/64b7f0c2a1b2c3d4e5f60718/add-seats", json={"seats": 5}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"