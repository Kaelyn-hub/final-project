MIN_GROUP_SIZE = 5


def averages(df):
    return {
        "avg_sleep_duration": round(float(df["sleep_duration"].mean()), 2),
        "avg_sleep_quality": round(float(df["sleep_quality"].mean()), 2),
        "avg_stress_level": round(float(df["stress_level"].mean()), 2),
    }


def summarize_age_gender(df, age, age_range, gender):
    """Compare people near `age` (and of `gender`) with everyone."""
    age_min, age_max = age - age_range, age + age_range

    mask = df["age"].between(age_min, age_max)
    if gender != "All":
        mask &= df["gender"] == gender
    group_df = df[mask]

    return {
        "age_min": age_min,
        "age_max": age_max,
        "gender": gender,
        "count": int(len(group_df)),
        "group": averages(group_df) if len(group_df) else None,
        "overall": averages(df),
        "small_group": len(group_df) < MIN_GROUP_SIZE,
    }