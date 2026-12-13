def test_the_frontend_origin_is_allowed_to_call_the_api(client):
    origin = "http://localhost:5173"

    response = client.options(
        "/api/events",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )

    assert response.headers.get("access-control-allow-origin") == origin


def test_an_unknown_origin_is_not_allowed(client):
    response = client.options(
        "/api/events",
        headers={
            "Origin": "http://evil.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.headers.get("access-control-allow-origin") is None