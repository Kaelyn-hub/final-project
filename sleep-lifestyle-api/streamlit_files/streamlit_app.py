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

st.title("How Does Sleep Impact Your Health?")
st.write("Input your data to find out.")


#Fixture #1
st.header("How much sleep do you average per night?")
min_hours = st.slider("Sleep amount, in hours",
                    min_value=5.8,
                    max_value=8.5,
                    value=6.0,
                    step= 0.1)

try:
    records = fetch_records("/sleep/stats", {"min_hours": min_hours})
except requests.RequestException as error:
    logger.warning(f"Cannot retrieve sleep data summary: {error}")
    st.error("Cannot load health data. Check that the API is running.")
    st.stop()

if not records:
    st.info("No sleep data matches your input.")
else:
    st.write(f"According to your input, you average {min_hours} hours of sleep per night.")
    first_record = records[0]
    st.write(f"Your average stress is estimated to be {first_record["average_stress"]} out of 10.")
    st.write(f"Your average sleep quality is estimated to be {first_record["average_quality"]} out of 10.")

    sleep_df = pd.DataFrame(records)
    st.line_chart(sleep_df,
        x="sleep_duration",
        y=["average_stress", "average_quality"],
        color=["#FF0000", "#00FF00"])

# import Bridget's feature
from features import age_gender

st.divider()
age_gender.render()