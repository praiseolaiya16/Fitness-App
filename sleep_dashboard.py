import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

def display_sleep_dashboard(sleep_data: pd.DataFrame):
    st.title("🛌 Sleep Tracking Dashboard")

    if sleep_data.empty:
        st.info("No sleep records available yet.")
        return

    # Summary
    avg_sleep = sleep_data["hours"].mean()
    st.metric("Average Sleep Duration", f"{avg_sleep:.1f} hrs")

    # Sleep quality count
    quality_counts = sleep_data["quality"].value_counts()
    st.subheader("Sleep Quality Breakdown")
    st.bar_chart(quality_counts)

    # Line chart over time
    st.subheader("Sleep Duration Over Time")
    sleep_data_sorted = sleep_data.sort_values("date")
    st.line_chart(sleep_data_sorted.set_index("date")["hours"])
