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