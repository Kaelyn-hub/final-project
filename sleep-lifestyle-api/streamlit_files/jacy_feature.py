import pandas as pd
import requests
import streamlit as st

from api_client import fetch_records


def show_jacy_feature():
    st.header("How Do Sleep Disorders Affect Your Health?")

    st.write(
        "Compare average sleep quality and stress levels "
        "for people with different sleep disorders."
    )

    disorder = st.selectbox(
        "Select a sleep disorder:",
        ["None", "Insomnia", "Sleep Apnea"]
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

    if selected.empty:
        st.info("No records found for this disorder.")
        return

    average_quality = selected.iloc[0]["average_quality"]
    average_stress = selected.iloc[0]["average_stress"]

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Average Sleep Quality", f"{average_quality:.2f}/10")

    with col2:
        st.metric("Average Stress Level", f"{average_stress:.2f}/10")

    st.subheader("Comparison Across Sleep Disorders")

    chart_df = df.set_index("sleep_disorder")[
        ["average_quality", "average_stress"]
    ]

    st.bar_chart(chart_df)

if __name__ == "__main__":
    show_jacy_feature()