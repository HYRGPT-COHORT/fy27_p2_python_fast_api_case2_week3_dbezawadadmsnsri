def test_root_route(client):
    """Tests the application root route."""

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Online Shopping API is running"


def test_register_user_success(client):
    """
    Tests successful user registration.
    Password must not be returned in the response.
    """

    response = client.post(
        "/api/users/register",
        json={
            "name": "Customer One",
            "username": "customer1",
            "email": "customer1@example.com",
            "password": "Secret@123",
            "role": "user"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Customer One"
    assert data["email"] == "customer1@example.com"

  
    assert "password" not in data


def test_register_duplicate_user(client):
    """Tests duplicate username/email is rejected."""

    payload = {
        "name": "Customer One",
        "username": "dupuser",
        "email": "duplicate@example.com",
        "password": "Secret@123",
        "role": "user"
    }

    first = client.post("/api/users/register", json=payload)
    second = client.post("/api/users/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 400




def test_login_user_not_found(client):
    """Tests login with a username not in the database."""

    response = client.post(
        "/api/users/login",
        data={
            "username": "ghost_user",
            "password": "Secret@123"
        }
    )

    assert response.status_code == 401


def test_invalid_token_is_rejected(client):
    """
    Tests that a protected route rejects an invalid JWT.
    Uses /api/cart/{user_id} which requires authentication.
    """

    response = client.get(
        "/api/cart/1",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
