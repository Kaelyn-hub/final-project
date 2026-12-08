import logging

import altair as alt
import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records

logger = logging.getLogger(__name__)

# bridget's feature

def render():
    st.header("How do people your age and gender sleep?")

    left, middle, right = st.columns(3)
    age = left.number_input("Age", min_value=18, max_value=100, value=35, step=1, key="ag_age")
    age_range = middle.slider("Include people within ± years", 0, 30, 5, key="ag_range")
    gender = right.selectbox("Gender", ["All", "Female", "Male"], key="ag_gender")

    try:
        result = fetch_records(
            "/sleep/profile",
            {"age": int(age), "age_range": age_range, "gender": gender},
        )
    except requests.RequestException as error:
        logger.warning(f"Cannot load sleep profile: {error}")
        st.error("Cannot load this profile. Check that the API is running and data is uploaded.")
        return

    if result["count"] == 0:
        st.info(
            f"No one in the data is aged {result['age_min']} to {result['age_max']} "
            f"({gender}). Try a wider age range."
        )
        return

    st.write(
        f"Comparing {result['count']} people aged {result['age_min']} to "
        f"{result['age_max']} ({gender}) with everyone in the data."
    )
    if result["small_group"]:
        st.warning("Fewer than 5 people match, so these averages are unreliable.")

    group, overall = result["group"], result["overall"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Avg sleep (hours)", group["avg_sleep_duration"],
              delta=round(group["avg_sleep_duration"] - overall["avg_sleep_duration"], 2))
    c2.metric("Avg sleep quality (1-10)", group["avg_sleep_quality"],
              delta=round(group["avg_sleep_quality"] - overall["avg_sleep_quality"], 2))
    c3.metric("Avg stress (1-10)", group["avg_stress_level"],
              delta=round(group["avg_stress_level"] - overall["avg_stress_level"], 2),
              delta_color="inverse")  # lower stress shows as good

    chart_df = pd.DataFrame({
        "measure": ["Sleep (hrs)", "Sleep quality", "Stress"],
        "Your group": [group["avg_sleep_duration"], group["avg_sleep_quality"], group["avg_stress_level"]],
        "Everyone": [overall["avg_sleep_duration"], overall["avg_sleep_quality"], overall["avg_stress_level"]],
    }).melt(id_vars="measure", var_name="who", value_name="average")

    chart = alt.Chart(chart_df).mark_bar().encode(
        x=alt.X("who:N", title=None),
        y=alt.Y("average:Q", title="Average"),
        color=alt.Color("who:N", title=None),
        column=alt.Column("measure:N", title=None),
    )
    st.altair_chart(chart)