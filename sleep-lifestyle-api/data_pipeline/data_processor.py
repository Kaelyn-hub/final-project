import logging
import pandas as pd

logger = logging.getLogger(__name__)


def remove_duplicates(df):
    """Remove duplicate rows."""
    before = len(df)
    df = df.drop_duplicates()
    logger.debug(f"remove_duplicates: {before} → {len(df)} rows")
    return df


def handle_missing(df, axis="rows"):
    """Drop rows or columns containing missing values."""
    if axis == "rows":
        before = len(df)
        df = df.dropna()
        logger.debug(f"handle_missing: {before} → {len(df)} rows")

    elif axis == "columns":
        before = len(df.columns)
        df = df.dropna(axis=1)
        logger.debug(f"handle_missing: {before} → {len(df.columns)} columns")

    else:
        logger.error(f"Unsupported axis: {axis}")
        raise ValueError(f"Unsupported axis: {axis}")

    return df

def remove_outliers(df, columns, method, threshold):
    """Remove outliers from the specified numeric columns."""

    if method not in ["iqr", "zscore"]:
        logger.error(f"Unsupported outlier method: {method}")
        raise ValueError(f"Unsupported outlier method: {method}")

    for column in columns:
        if column not in df.columns:
            logger.warning(f"Column not found: {column}")
            continue

        if not pd.api.types.is_numeric_dtype(df[column]):
            logger.warning(f"Column is not numeric: {column}")
            continue

        before = len(df)

        if method == "iqr":
            q1 = df[column].quantile(0.25)
            q3 = df[column].quantile(0.75)
            iqr = q3 - q1

            lower = q1 - threshold * iqr
            upper = q3 + threshold * iqr

            df = df[(df[column] >= lower) & (df[column] <= upper)]

            logger.debug(
                f"{column}: lower={lower}, upper={upper}, "
                f"removed={before - len(df)}"
            )

        elif method == "zscore":
            mean = df[column].mean()
            std = df[column].std()

            if std != 0:
                z_scores = (df[column] - mean).abs() / std
                df = df[z_scores <= threshold]

            logger.debug(
                f"{column}: method={method}, threshold={threshold}, "
                f"removed={before - len(df)}"
            )

    return df

def process_data(df, config):
    """Apply the processing steps enabled in the configuration."""
    processing = config["processing"]

    if processing["remove_duplicates"]:
        df = remove_duplicates(df)

    if processing["missing"]["enabled"]:
        df = handle_missing(
            df,
            processing["missing"]["axis"]
        )

    if processing["outliers"]["enabled"]:
        df = remove_outliers(
            df,
            processing["outliers"]["columns"],
            processing["outliers"]["method"],
            processing["outliers"]["threshold"]
        )

    return df


def create_cleaning_report(df_before, df_after):
    """Return a dictionary summarizing the cleaning results."""
    return {
        "rows_before": len(df_before),
        "rows_after": len(df_after),
        "rows_removed": len(df_before) - len(df_after),
        "columns_before": len(df_before.columns),
        "columns_after": len(df_after.columns),
        "columns_removed": len(df_before.columns) - len(df_after.columns)
    }


# raw CSV header -> database column name
SLEEP_RENAMES = {
    "Person ID": "person_id",
    "Gender": "gender",
    "Age": "age",
    "Occupation": "occupation",
    "Sleep Duration": "sleep_duration",
    "Quality of Sleep": "sleep_quality",
    "Physical Activity Level": "physical_activity",
    "Stress Level": "stress_level",
    "BMI Category": "bmi_category",
    "Blood Pressure": "blood_pressure",
    "Heart Rate": "heart_rate",
    "Daily Steps": "daily_steps",
    "Sleep Disorder": "sleep_disorder",
}


def clean_sleep_data(df):
    """Dataset-specific cleanup, run once when data is uploaded/seeded.

    - rename columns to snake_case
    - blank Sleep Disorder means "no disorder", so fill with "None"
    - merge duplicate category labels
    - split blood pressure "120/80" into systolic and diastolic integers
    """
    df = df.rename(columns=SLEEP_RENAMES).copy()

    df["sleep_disorder"] = df["sleep_disorder"].fillna("None")
    df["bmi_category"] = df["bmi_category"].replace({"Normal Weight": "Normal"})
    df["occupation"] = df["occupation"].replace(
        {"Sales Representative": "Salesperson"}
    )

    try:
        bp = df["blood_pressure"].str.split("/", expand=True).astype(int)
    except (ValueError, TypeError, AttributeError):
        logger.error("Invalid blood pressure format")
        raise ValueError("Invalid blood pressure format (expected e.g. 120/80)")

    df["systolic"] = bp[0]
    df["diastolic"] = bp[1]
    df = df.drop(columns="blood_pressure")

    logger.debug("Cleaned sleep data: %s rows", len(df))
    return df