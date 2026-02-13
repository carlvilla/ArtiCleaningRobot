import importlib
from io import BytesIO, StringIO

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Set a temporary database for testing
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("DEFAULT_ROBOT", "premium")
    monkeypatch.setenv("REST_API_URL", "http://localhost:8000")

    # Import db module after setting env variables
    import src.db.db

    # Reload db module to use different db per test
    importlib.reload(src.db.db)

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def map_is_set(client: TestClient):
    test_set_map(client)
    return client


def test_set_map(client: TestClient) -> None:
    txt = b"xxxxxoooooxxxxx\nooooooooooooooo\nooooooooooooooo\nooooooooooooooo\noooooxxxxxooooo\n"
    files = {"file": ("map.txt", BytesIO(txt), "text/plain")}
    response = client.post("/set-map", files=files)
    assert response.status_code == 200


def test_clean_sucess(map_is_set: TestClient) -> None:
    payload = {
        "x": 1,
        "y": 0,
        "actions": ["east:3", "south:2", "east:2", "north:1", "west:2"],
    }
    response = map_is_set.post("/clean", json=payload)
    data = response.json()
    assert response.status_code == 200
    assert data["cleaned_tiles"] == [
        [1, 0],
        [1, 1],
        [1, 2],
        [1, 3],
        [2, 3],
        [3, 3],
        [3, 4],
        [3, 5],
        [2, 5],
        [2, 4],
    ]
    assert data["session_final_state"] == "completed"


def test_clean_collision(map_is_set: TestClient) -> None:
    payload = {
        "x": 2,
        "y": 2,
        "actions": ["east:3", "south:2", "east:2", "north:1", "west:2"],
    }
    response = map_is_set.post("/clean", json=payload)
    data = response.json()
    assert response.status_code == 200
    assert data["cleaned_tiles"] == [
        [2, 2],
        [2, 3],
        [2, 4],
        [2, 5],
        [3, 5],
    ]
    assert data["session_final_state"] == "error"


def test_history(map_is_set: TestClient) -> None:
    payload_1 = {
        "x": 1,
        "y": 0,
        "actions": ["east:3", "south:2", "east:2", "north:1", "west:2"],
    }
    payload_2 = {
        "x": 0,
        "y": 0,
        "actions": ["east:3", "south:2"],
    }
    payload_3 = {
        "x": 3,
        "y": 0,
        "actions": ["east:6"],
    }
    map_is_set.post("/clean", json=payload_1)
    map_is_set.post("/clean", json=payload_2)
    map_is_set.post("/clean", json=payload_3)

    response = map_is_set.get("/history")
    csv_text = response.text
    df = pd.read_csv(StringIO(csv_text))

    assert df.iloc[0]["session_final_state"] == "completed"
    assert df.iloc[0]["num_actions"] == 10
    assert df.iloc[0]["num_cleaned_tiles"] == 10

    assert df.iloc[1]["session_final_state"] == "error"
    assert df.iloc[1]["num_actions"] == 0
    assert df.iloc[1]["num_cleaned_tiles"] == 0

    assert df.iloc[2]["session_final_state"] == "completed"
    assert df.iloc[2]["num_actions"] == 6
    assert df.iloc[2]["num_cleaned_tiles"] == 4

    assert response.status_code == 200
