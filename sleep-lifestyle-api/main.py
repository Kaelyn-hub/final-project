import io
import logging
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI, File, HTTPException, Query, UploadFile

from src import (
    HealthResponse,
    ProcessConfig,
    SleepStorage,
    SleepCache,
    SleepUploadInfo,
    SleepDataResponse,
    SleepProcessingReport,
    SleepStatsResponse,
    SleepProfileResponse,
    setup_logging,
    log_requests,
)
from src.storage import NUMERIC_COLUMNS, SLEEP_COLUMNS
from data_pipeline import (
    SLEEP_RENAMES,
    clean_sleep_data,
    create_cleaning_report,
    process_data,
    validate_dataframe,
)

from src.age_gender import summarize_age_gender

setup_logging(verbose=True)
logger = logging.getLogger(__name__)

app = FastAPI(title="Sleep Health API", version="1.0.0")
app.middleware("http")(log_requests)

storage = SleepStorage()
cache = SleepCache()


@app.get("/health", response_model=HealthResponse)
def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/upload", response_model=SleepUploadInfo)
async def upload_records(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension != ".csv":
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported"
        )

    contents = await file.read()

    try:
        df = pd.read_csv(io.BytesIO(contents))
    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        UnicodeDecodeError,
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid or unreadable CSV file"
        )

    # the CSV uses the original headers, e.g. "Sleep Duration"
    if set(df.columns) != set(SLEEP_RENAMES):
        raise HTTPException(
            status_code=400,
            detail="Invalid sleep dataset columns"
        )

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="CSV must contain at least one record"
        )

    try:
        df = clean_sleep_data(df)
        df = validate_dataframe(df, SLEEP_COLUMNS, NUMERIC_COLUMNS)
    except ValueError as error:
        logger.warning("Upload rejected: %s", error)
        raise HTTPException(status_code=400, detail=str(error))

    df = df[SLEEP_COLUMNS]
    storage.save(df)
    cache.invalidate()

    logger.info(
        "Uploaded records: filename=%s, rows=%s",
        file.filename, len(df)
    )

    return {
        "filename": file.filename,
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
    }


@app.get("/records", response_model=SleepDataResponse)
def get_records(limit: int = Query(default=100, ge=1)):
    cached = cache.get(limit)

    if cached is not None:
        logger.info("Cache hit for records: limit=%s", limit)
        return cached

    records = storage.select_columns(SLEEP_COLUMNS, limit)
    total = storage.count_records()

    response = {
        "data": records,
        "total_rows": total,
    }

    cache.set(limit, response)

    logger.info("Retrieved records: returned_rows=%s", len(records))
    return response


@app.get("/records/search", response_model=list[dict])
def query_records(
    columns: list[str] = Query(default=["sleep_quality"]),
    min_sleep_quality: float = Query(default=0, ge=0, le=10),
    limit: int = Query(default=100, ge=1),
):
    try:
        records = storage.query_records(columns, min_sleep_quality, limit)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    logger.info(
        "Queried records: columns=%s, min_sleep_quality=%s, returned_rows=%s",
        columns, min_sleep_quality, len(records)
    )

    return records


@app.post("/records/process", response_model=SleepProcessingReport)
def process_records(config: ProcessConfig):
    df = storage.get()

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="No records to process"
        )

    config_dict = config.model_dump()

    for column in config.validation.numeric_columns:
        if column not in df.columns:
            raise HTTPException(
                status_code=400,
                detail=f"Numeric column not found: {column}"
            )

    try:
        validated_df = validate_dataframe(
            df,
            config.validation.required_columns,
            config.validation.numeric_columns
        )

        validation_rows_removed = len(df) - len(validated_df)
        validated_copy = validated_df.copy()

        processed_df = process_data(validated_df, config_dict)

        cleaning_report = create_cleaning_report(
            validated_copy, processed_df
        )

    except ValueError as error:
        logger.warning("Processing failed: %s", error)
        raise HTTPException(status_code=400, detail=str(error))

    storage.save(processed_df)
    cache.invalidate()

    logger.info(
        "Processed records: validation_removed=%s, rows_before=%s, rows_after=%s",
        validation_rows_removed,
        len(validated_copy),
        len(processed_df)
    )

    return {
        "validation_rows_removed": validation_rows_removed,
        "cleaning_report": cleaning_report,
    }

#Kaelyn's Feature:

@app.get("/occupation-summary", response_model=list[dict])
def occupation_summary():
    cached = cache.get_params("occupation-summary", {})
    if cached is not None:
        return cached

    df = storage.get()

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="No sleep records available."
        )

    summary = (
        df.groupby("occupation")
        .agg(
            total_people=("person_id", "count"),
            avg_sleep_duration=("sleep_duration", "mean"),
            avg_sleep_quality=("sleep_quality", "mean"),
            avg_stress_level=("stress_level", "mean"),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    cache.set_params("occupation-summary", {}, summary)
    return summary

#Sam's endpoint/feature
@app.get("/sleep/stats", response_model=list[SleepStatsResponse])
def get_sleep_stats(
    min_hours: float = Query(default=5.8, ge=5.8)):
        
    df = storage.get()
    filtered_df = df[df["sleep_duration"] >= min_hours]

    if filtered_df.empty:
        logger.info(f"No sleep data matches input")
        raise HTTPException(status_code=404, detail="No sleep data matches input")

    stats = (
        filtered_df.groupby("sleep_duration").agg(
            average_stress = ("stress_level", "mean"),
            average_quality = ("sleep_quality", "mean"),
        )
        .reset_index())
    stats = stats.round(2)
    return stats.to_dict(orient="records")

# Jacy: Sleep Disorder Comparison
@app.get("/sleep/disorders")
def get_sleep_disorder_stats():
    cached = cache.get_params("sleep_disorders", {})

    if cached is not None:
        logger.info("Cache hit for sleep disorder statistics")
        return cached

    df = storage.get()

    if df.empty:
        logger.warning("No sleep records available for disorder statistics")
        return []

    stats = (
        df.groupby("sleep_disorder", dropna=False)
        .agg(
            average_quality=("sleep_quality", "mean"),
            average_stress=("stress_level", "mean"),
        )
        .reset_index()
    )

    stats["sleep_disorder"] = stats["sleep_disorder"].fillna("None")
    stats = stats.round(2)

    result = stats.to_dict(orient="records")

    cache.set_params("sleep_disorders", {}, result)

    logger.info(
        "Calculated sleep disorder statistics: groups=%s",
        len(result)
    )

    return result

@app.get("/sleep/profile", response_model=SleepProfileResponse)
def get_sleep_profile(
    age: int = Query(default=35, ge=18, le=100),
    age_range: int = Query(default=5, ge=0, le=30),
    gender: Literal["All", "Male", "Female"] = Query(default="All"),
):
    params = {"age": age, "age_range": age_range, "gender": gender}

    cached = cache.get_params("sleep_profile", params)
    if cached is not None:
        logger.info("Cache hit for sleep profile: %s", params)
        return cached

    df = storage.get()
    if df.empty:
        raise HTTPException(
            status_code=404, detail="No records loaded. Upload the dataset first."
        )

    result = summarize_age_gender(df, age, age_range, gender)
    cache.set_params("sleep_profile", params, result)

    logger.info("Sleep profile: %s, count=%s", params, result["count"])
    return result
