def test_normal_user_cannot_create_an_event(client, user_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    
    
def test_admin_can_create_an_event(client, admin_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 201    