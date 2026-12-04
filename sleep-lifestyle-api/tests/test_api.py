import pytest

from src import SleepStorage
from src.storage import SLEEP_COLUMNS
import main


def test_records_persist_and_are_cleaned(client, test_storage, uploaded_records):
    new_storage = SleepStorage(test_storage.db_path)

    df = new_storage.get()
    assert len(df) == 20
    assert list(df.columns) == SLEEP_COLUMNS
    assert new_storage.count_records() == 20

    # cleaning happened on upload
    assert df.isna().sum().sum() == 0
    assert (df["sleep_disorder"] == "None").sum() == 12
    assert "Normal Weight" not in set(df["bmi_category"])
    assert "Sales Representative" not in set(df["occupation"])
    assert df.loc[0, "systolic"] == 126 and df.loc[0, "diastolic"] == 83

    stored = new_storage.select_columns(["age"], limit=100)
    response = client.get("/records", params={"limit": 100})

    assert response.status_code == 200
    assert [row["id"] for row in stored] == list(range(1, 21))
    assert [row["id"] for row in response.json()["data"]] == list(range(1, 21))


def test_cache_and_processing(client, uploaded_records, processing_body):
    response = client.get("/records", params={"limit": 100})
    assert response.status_code == 200
    assert main.cache.get(100) == response.json()

    small_response = client.get("/records", params={"limit": 1})
    assert small_response.status_code == 200
    assert main.cache.get(1) == small_response.json()

    repeat = client.get("/records", params={"limit": 100})
    assert repeat.json() == response.json()

    processed = client.post("/records/process", json=processing_body)
    assert processed.status_code == 200
    report = processed.json()

    assert report["validation_rows_removed"] == 0
    assert report["cleaning_report"]["rows_before"] == 20
    assert report["cleaning_report"]["rows_after"] == 19  # heart_rate 120 removed

    assert main.cache.get(100) is None
    assert main.cache.get(1) is None

    updated = client.get("/records", params={"limit": 100})
    assert updated.status_code == 200
    assert updated.json()["total_rows"] == 19
    assert main.cache.get(100) == updated.json()


def test_cache_hit_skips_database(client, uploaded_records, monkeypatch):
    first = client.get("/records", params={"limit": 100})
    assert first.status_code == 200

    def fail_if_called(*args, **kwargs):
        pytest.fail("Database should not be called on cache hit")

    monkeypatch.setattr(main.storage, "select_columns", fail_if_called)
    monkeypatch.setattr(main.storage, "count_records", fail_if_called)

    second = client.get("/records", params={"limit": 100})
    assert second.status_code == 200
    assert second.json() == first.json()


def test_search_filters_by_sleep_quality(client, uploaded_records):
    response = client.get(
        "/records/search",
        params={"columns": ["sleep_quality"], "min_sleep_quality": 8},
    )
    assert response.status_code == 200
    qualities = [row["sleep_quality"] for row in response.json()]
    assert qualities and all(q >= 8 for q in qualities)
    assert qualities == sorted(qualities, reverse=True)


def test_search_rejects_unknown_column(client, uploaded_records):
    response = client.get("/records/search", params={"columns": ["bogus"]})
    assert response.status_code == 400


def test_upload_rejects_bad_input(client):
    not_csv = client.post("/upload", files={"file": ("x.txt", b"hi", "text/plain")})
    assert not_csv.status_code == 400

    bad_cols = client.post(
        "/upload", files={"file": ("x.csv", b"a,b\n1,2\n", "text/csv")}
    )
    assert bad_cols.status_code == 400
    assert bad_cols.json()["detail"] == "Invalid sleep dataset columns"
