#############################################################################
# modules.py
#
# This file contains modules that may be used throughout the app.
#
# You will write these in Unit 2. Do not change the names or inputs of any
# function other than the example.
#############################################################################
import streamlit as st
import pandas as pd
import altair as alt
import datetime

from internals import create_component



# This one has been written for you as an example. You may change it as wanted.
def display_my_custom_component(value):
    pass


def display_activity_summary(workouts_list):
    if not workouts_list:
        st.write("No workout data available.")
        return

    total_steps = sum(workout['steps'] for workout in workouts_list)
    total_distance = sum(workout['distance'] for workout in workouts_list)
    total_time = len(workouts_list) * 0.5

    col1, col2 = st.columns([3, 1]) # Line written by Gemini

    with col1: # Line written by Gemini
        st.subheader("My Activity")
        st.markdown("**Stats for performance chart**")

        st.write(f"**Total steps:** {total_steps}")
        st.write(f"**Distance:** {total_distance:.2f} km")
        st.write(f"**Time:** {total_time:.1f} hrs")

        # Prepare data for Altair chart
        chart_data = pd.DataFrame(workouts_list) # Line written by Gemini
        chart_data['time_interval'] = [0.5 * (i + 1) for i in range(len(chart_data))] # Line written by Gemini
        chart_data['cumulative_steps'] = chart_data['steps'].cumsum() # Line written by Gemini
 
        # Add a starting point at (0, 0)
        start_row = pd.DataFrame({'time_interval': [0], 'cumulative_steps': [0]}) # Line written by Gemini
        chart_data = pd.concat([start_row, chart_data], ignore_index=True) # Line written by Gemini

        # Create Altair chart
        chart = alt.Chart(chart_data).mark_line().encode(  
            x=alt.X('time_interval', title='Time (Hours)'),
            y=alt.Y('cumulative_steps', title='Cumulative Steps', scale=alt.Scale(domain=(0, chart_data['cumulative_steps'].max() + 2000))),
        ) # Lines written by Gemini

        # Customize Y-axis ticks 
        chart = chart.configure_axisY(
            tickCount=int((chart_data['cumulative_steps'].max() + 2000) / 2000)
        ) # Lines written by Gemini

        col_chart, col_circles = st.columns([3, 1]) # Line written by Gemini
        with col_chart: # Line written by Gemini
            st.altair_chart(chart, use_container_width=True) # Line written by Gemini

        with col_circles: # Line written by Gemini
            st.markdown(
                f"""
                <div style="display: flex; flex-direction: column; align-items: center; margin-left: 30px;">
                <div style="border: 1px solid #ccc; border-radius: 50%; width: 80px; height: 80px; display: flex; flex-direction: column; align-items: center; justify-content: center; margin-bottom: 10px; text-align: center;">
                    <strong style="font-size: 14px; line-height: 1.2;">{total_distance:.2f} km</strong>
                    <span style="font-size: 12px;">Distance</span>
                </div>
                <div style="border: 1px solid #ccc; border-radius: 50%; width: 80px; height: 80px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;">
                    <strong style="font-size: 14px; line-height: 1.2;">{total_time:.1f} hrs</strong>
                    <span style="font-size: 12px;">Time</span>
                </div>
                </div>
                """,
                unsafe_allow_html=True
            ) # Lines written by Gemini

    with col2: # Line written by Gemini
        st.markdown("**Activity**") # Line written by Gemini
        time_frame = st.selectbox("Select time frame", ["Weekly", "Monthly", "Yearly"]) # Line written by Gemini
#----------------


def display_post(username, user_image, timestamp, content, post_image):
    """Write a good docstring here."""
    pass


def display_recent_workouts(workouts_list):
    """Write a good docstring here."""
    pass


def display_genai_advice(timestamp, content, image):
    """Write a good docstring here."""
    st.markdown("### 🌟 AI-Generated Advice")
    st.write(f"🕒 **Timestamp:** {timestamp}")
    st.write(f"💬 **Advice:** {content}")

    if image:
        st.image(image, caption="Motivational Image", use_column_width=True)
    pass
