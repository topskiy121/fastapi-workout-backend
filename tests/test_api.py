async def test_guard(ac):
    response = await ac.get("/workouts")
    assert response.status_code==401
    assert "x-process-time" in response.headers

async def test_feedback(ac):
    response = await ac.get("/nonexistent-route")
    assert response.status_code==404

async def test_jwt(ac):
    response = await ac.get(
        "/workouts", headers={"Authorization": "Bearer fake_token"}
    )

    assert response.status_code== 401
    assert "detail" in response.json()

async def test_valid(ac):
    response = await ac.post("/auth/register", json={})

    assert response.status_code == 422
    assert "detail" in response.json()

async def test_200(ac):
    response = await ac.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "/workouts" in data["paths"]

async def test_register_and_login(ac):
    email = "test@example.com"
    password = "test"

    response = await ac.post("/auth/register", json={"email": email, "password": password},)
    assert response.status_code == 200

    response = await ac.post("/auth/login", data={"username": email, "password": password},)
    assert response.status_code == 200

    body = response.json()
    assert "access_token" in body

async def test_create_and_get_workout(ac, auth_headers):
    response = await ac.post("/workouts", headers=auth_headers, json={"title": "test"},)
    assert response.status_code == 201

    response = await ac.get("/workouts", headers=auth_headers)
    assert response.status_code == 200

    workouts =  response.json()
    assert len(workouts) == 1
    assert workouts[0]["title"] == "test"