import pytest

SOME_ID = "64b7f0c2a1b2c3d4e5f60718"


@pytest.mark.parametrize(
    "path",
    [f"/api/events/{SOME_ID}/book", f"/api/bookings/{SOME_ID}/cancel"],
)
def test_booking_routes_require_a_login(client, path):
    response = client.post(path, json={"tickets": 1})

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"