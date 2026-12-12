import pytest

# A well-formed id, so a missing guard shows up as a 404 and not a crash.
SOME_EVENT_ID = "64b7f0c2a1b2c3d4e5f60718"


@pytest.mark.parametrize(
    "method, path",
    [
        ("POST", "/api/events"),
        ("GET", "/api/events/search"),
        ("PUT", f"/api/events/{SOME_EVENT_ID}"),
        ("DELETE", f"/api/events/{SOME_EVENT_ID}"),
    ],
)
def test_event_routes_require_a_login(client, event_payload, method, path):
    response = client.request(method, path, json=event_payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"