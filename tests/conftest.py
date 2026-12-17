from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from database import Model, new_session
from httpx import AsyncClient, ASGITransport
from main import app
import pytest

TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres_password@localhost:5432/test_workout_db"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool
)

new_session.configure(bind=test_engine)

@pytest.fixture(autouse=True)
async def prepare_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Model.metadata.drop_all)

@pytest.fixture
def sample_workout():
    return {
        "title": "Пробежка",
        "duration": 30
    }

@pytest.fixture
async def ac():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client

@pytest.fixture
async def auth_headers(ac):
    email = "test1@example.com"
    password = "test1"
    
    response = await ac.post("auth/register", json={"email": email, "password": password},)
    response = await ac.post("auth/login", data={"username": email, "password": password},)
    
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}