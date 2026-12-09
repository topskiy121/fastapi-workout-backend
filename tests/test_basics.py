import pytest
import asyncio

def test_sync():
    assert 1+1==2

async def test_async():
    await asyncio.sleep(0.1)
    assert "fastapi"=="fastapi"

def test_workout_fixture(sample_workout):
    assert sample_workout["title"]=="Пробежка"
    assert sample_workout["duration"] >= 0

@pytest.mark.parametrize(argnames="a,b,expected", argvalues=[(1,100,101),(1,99,100),(1,98,99)])
def test_sloshenie(a,b,expected):
    assert a+b==expected

def test_division():
    with pytest.raises(ZeroDivisionError):
        1 / 0