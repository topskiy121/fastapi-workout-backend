from httpx import AsyncClient, ASGITransport
from main import app
import pytest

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