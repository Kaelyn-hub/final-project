import pandas as pd
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

#Making sure that the endpoint returns data

#Sam: Making sure that the endpoint returns data
def test_get_sleep_stats():
    response = client.get("/sleep/stats")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

    for record in data:
        assert "sleep_duration" in record
        assert "average_stress" in record
        assert "average_quality" in record

#Making sure that the endpoint filters the data correctly

#Sam: Making sure that the endpoint filters the data correctly
def test_get_sleep_stats_with_filter():
    response = client.get("/sleep/stats?min_hours=7.0")
    assert response.status_code == 200

    data = response.json()
    for record in data:
        assert record["sleep_duration"] >= 7.0

# Jacy: Check that sleep disorder data is returned
def test_get_sleep_disorder_stats():
    response = client.get("/sleep/disorders")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

    for record in data:
        assert "sleep_disorder" in record
        assert "average_quality" in record
        assert "average_stress" in record

# Jacy: Check that caching works
def test_sleep_disorder_cache(monkeypatch):
    import main

    main.cache.invalidate()

    calls = {"count": 0}
    original_get = main.storage.get

    def count_calls():
        calls["count"] += 1
        return original_get()

    monkeypatch.setattr(main.storage, "get", count_calls)

    client.get("/sleep/disorders")
    client.get("/sleep/disorders")

    assert calls["count"] == 1

    main.cache.invalidate()

# Bridget - check if nobody matches age range, should return an empty group, not an error
def test_sleep_profile_no_matches():
    response = client.get(
        "/sleep/profile", params={"age": 90, "age_range": 0, "gender": "All"}
    )
    assert response.status_code == 200

    data = response.json()
    assert data["count"] == 0
    assert data["group"] is None
    assert data["small_group"] is True

#Kaelyn - check that occupation summary data is correctly returned:
def test_get_occupation_summary():
    response = client.get("/occupation-summary")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

    for record in data:
        assert "occupation" in record
        assert "total_people" in record
        assert "avg_sleep_duration" in record
        assert "avg_sleep_quality" in record
        assert "avg_stress_level" in record

#Check that empty data returns a 400 error 
def test_occupation_summary_no_data(monkeypatch):
    import main

    main.cache.invalidate()
    monkeypatch.setattr(main.storage, "get", lambda: pd.DataFrame())
    response = client.get("/occupation-summary")
    assert response.status_code == 400
    assert response.json()["detail"] == "No sleep records available."