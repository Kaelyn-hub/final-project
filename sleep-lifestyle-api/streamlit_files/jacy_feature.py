
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records


def show_jacy_feature():
    st.header("How Do Sleep Disorders Affect Your Health?")

    st.write(
        "Explore how average sleep quality and stress levels "
        "differ between sleep disorder groups."
    )

    disorder = st.selectbox(
        "Select a sleep disorder:",
        ["None", "Insomnia", "Sleep Apnea"],
        format_func=lambda x: "No Sleep Disorder" if x == "None" else x
    )

    try:
        records = fetch_records("/sleep/disorders")
    except requests.RequestException:
        st.error("Cannot connect to the sleep disorder API.")
        return

    if not records:
        st.warning("No sleep data is available yet.")
        return

    df = pd.DataFrame(records)

    selected = df[df["sleep_disorder"] == disorder]
    baseline = df[df["sleep_disorder"] == "None"]

    if selected.empty:
        st.info("No data found for this sleep disorder.")
        return

    average_quality = float(selected.iloc[0]["average_quality"])
    average_stress = float(selected.iloc[0]["average_stress"])

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Average Sleep Quality",
            f"{average_quality:.2f}/10"
        )

    with col2:
        st.metric(
            "Average Stress Level",
            f"{average_stress:.2f}/10"
        )

    if baseline.empty:
        st.info("Comparison data is unavailable.")
        return

    baseline_quality = float(baseline.iloc[0]["average_quality"])
    baseline_stress = float(baseline.iloc[0]["average_stress"])




    if disorder == "None":
        comparison = df.copy()
        st.subheader("Comparing All Sleep Disorder Groups")
    else:
        comparison = df[
            df["sleep_disorder"].isin(["None", disorder])
        ].copy()
        st.subheader(f"{disorder} vs. No Sleep Disorder")

    comparison["sleep_disorder"] = comparison[
        "sleep_disorder"
    ].replace({"None": "No Sleep Disorder"})

    comparison = comparison.set_index("sleep_disorder")

    st.write("**Average Sleep Quality**")
    st.bar_chart(
        comparison[["average_quality"]].rename(
            columns={"average_quality": "Sleep Quality"}
        ),
        horizontal=True,
        x_label="Average Sleep Quality (0–10)",
        color="#438AD8",
        height=250
    )

    st.write("**Average Stress Level**")
    st.bar_chart(
        comparison[["average_stress"]].rename(
            columns={"average_stress": "Stress Level"}
        ),
        horizontal=True,
        x_label="Average Stress Level (0–10)",
        color="#E58A65",
        height=250
    )

    st.subheader("Key Takeaway")

    if disorder == "None":
        st.write(
            "In this dataset, people reporting no sleep disorder "
            "have the highest average sleep quality and the lowest "
            "average stress compared with people reporting "
            "insomnia or sleep apnea."
        )
    else:
        quality_diff = baseline_quality - average_quality
        stress_diff = average_stress - baseline_stress

        st.write(
            f"Compared with people reporting no sleep disorder, "
            f"people reporting {disorder.lower()} average "
            f"{quality_diff:.2f} points lower sleep quality and "
            f"{stress_diff:.2f} points higher stress."
        )


if __name__ == "__main__":
    show_jacy_feature()
