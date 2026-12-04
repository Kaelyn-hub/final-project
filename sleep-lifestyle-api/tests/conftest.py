from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
from src import SleepCache, SleepStorage

HERE = Path(__file__).resolve().parent
FIXTURES = next(
    p / "fixtures" for p in (HERE, HERE.parent) if (p / "fixtures").exists()
)


@pytest.fixture
def test_storage(tmp_path):
    return SleepStorage(tmp_path / "test_sleep.db")


@pytest.fixture
def client(test_storage, monkeypatch):
    monkeypatch.setattr(main, "storage", test_storage)
    monkeypatch.setattr(main, "cache", SleepCache())
    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def sample_csv_bytes():
    return (FIXTURES / "sample_sleep.csv").read_bytes()


@pytest.fixture
def uploaded_records(client, sample_csv_bytes):
    response = client.post(
        "/upload",
        files={"file": ("sample_sleep.csv", sample_csv_bytes, "text/csv")},
    )
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def processing_body():
    return {
        "validation": {
            "required_columns": ["age", "heart_rate", "sleep_duration"],
            "numeric_columns": ["age", "heart_rate", "sleep_duration"],
        },
        "processing": {
            "remove_duplicates": False,
            "missing": {"enabled": True, "axis": "rows"},
            "outliers": {
                "enabled": True,
                "columns": ["heart_rate"],
                "method": "iqr",
                "threshold": 1.5,
            },
        },
    }