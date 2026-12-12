from datetime import timedelta

from tests.helpers import make_event


def test_normal_user_cannot_delete_an_event(client, db, user_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.delete(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    assert db.events.count_documents({"_id": event_id}) == 1