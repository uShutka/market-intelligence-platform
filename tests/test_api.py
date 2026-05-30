def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_source(client):
    payload = {
        "name": "Unit Test Feed",
        "type": "mock_api",
        "base_url": None,
        "is_active": True,
    }

    create_response = client.post("/sources", json=payload)
    list_response = client.get("/sources")

    assert create_response.status_code == 201
    assert create_response.json()["name"] == "Unit Test Feed"
    assert any(source["name"] == "Unit Test Feed" for source in list_response.json())
