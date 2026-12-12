from datetime import timedelta

from tests.helpers import make_event


def test_normal_user_cannot_update_an_event(
    client, db, user_headers, event_payload
):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.put(
        f"/api/events/{event_id}", json=event_payload, headers=user_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"