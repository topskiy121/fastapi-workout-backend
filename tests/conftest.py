import pytest

@pytest.fixture
def sample_workout():
    return {
        "title": "Пробежка",
        "duration": 30
    }
