import pandas as pd
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


#Making sure that the endpoint returns data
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
def test_get_sleep_stats_with_filter():
    response = client.get("/sleep/stats?min_hours=7.0")
    assert response.status_code == 200

    data = response.json()
    for record in data:
        assert record["sleep_duration"] >= 7.0

