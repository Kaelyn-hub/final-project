import logging

import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)







#Kaelyn's feature:

st.title("Sleep Health Explorer")
st.write("Explore how sleep duration, sleep quality, and stress levels vary")

st.header("How does sleep vary by occupation?")

try:
    records = fetch_records("/occupation-summary")
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve occupation summary: {error}")
    st.error("Cannot load occupation data. Check that the API is running.")
    st.stop()

if not records:
    st.info("No occupation data available.")
else:
    occupation_df = pd.DataFrame(records)

    # user can select an occupation
    occupations = occupation_df["occupation"].tolist()

    selected_occupation = st.selectbox(
        "Choose an occupation",
        occupations
    )

    # Then retrieves data for selected occupation
    selected_data = occupation_df[
        occupation_df["occupation"] == selected_occupation].iloc[0]
    
    overall_sleep = (
        occupation_df["avg_sleep_duration"] * occupation_df["total_people"]
    ).sum() / occupation_df["total_people"].sum()

    overall_quality = (
        occupation_df["avg_sleep_quality"] * occupation_df["total_people"]
    ).sum() / occupation_df["total_people"].sum()

    overall_stress = (
        occupation_df["avg_stress_level"] * occupation_df["total_people"]
    ).sum() / occupation_df["total_people"].sum()

    st.subheader(f"Sleep statistics for {selected_occupation}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Sleep",
        f"{selected_data['avg_sleep_duration']} hours",
        delta=f"{selected_data['avg_sleep_duration'] - overall_sleep:.2f} hrs vs. overall"
    )

    col2.metric(
        "Average Sleep Quality",
        f"{selected_data['avg_sleep_quality']}/10",
        delta=f"{selected_data['avg_sleep_quality'] - overall_quality:.2f} vs. overall"
    )

    col3.metric(
        "Average Stress Level",
        f"{selected_data['avg_stress_level']}/10",
        delta=f"{selected_data['avg_stress_level'] - overall_stress:.2f} vs. overall",
        delta_color="inverse"
    )

    st.write(f"Number of people in this occupation: {selected_data['total_people']}")

    st.subheader("Compare occupations")

    st.write("Average sleep duration by occupation")
    st.bar_chart(
        occupation_df,
        x="occupation",
        y="avg_sleep_duration"
    )

    st.write("Average sleep quality by occupation")
    st.bar_chart(
        occupation_df,
        x="occupation",
        y="avg_sleep_quality"
    )

    st.write("Average stress level by occupation")
    st.bar_chart(
        occupation_df,
        x="occupation",
        y="avg_stress_level"
    )

    logger.info(
        f"Displayed occupation summary: groups={len(occupation_df)}"
    )