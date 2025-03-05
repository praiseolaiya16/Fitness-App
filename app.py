#############################################################################
# app.py
#
# This file contains the entrypoint for the app.
#
#############################################################################

import streamlit as st
from modules import display_my_custom_component, display_post, display_genai_advice, display_activity_summary, display_recent_workouts
from data_fetcher import get_user_posts, get_genai_advice, get_user_profile, get_user_sensor_data, get_user_workouts

#Uses sidebar navigation
def display_app_page():
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Home", "Activity Summary", "GenAI Advice", "Recent Workouts", "Posts"])

    # User ID
    user_id = "user2"

    # Fetch user profile and workouts
    user_profile = get_user_profile(user_id)
    workouts_list = get_user_workouts(user_id)

    # Display selected page content
    if page == "Home":
    # Display user profile information
        st.header(f"Hello, {user_profile['full_name']}!")  # Line written by Gemini
        st.image(user_profile['profile_image'], width=1000)  # Line written by Gemini

    elif page == "Activity Summary":
        display_activity_summary(workouts_list)

    elif page == "GenAI Advice":
        genai_advice = get_genai_advice(user_id)
        display_genai_advice(
            genai_advice["timestamp"], genai_advice["content"], genai_advice.get("image")
        )

    elif page == "Recent Workouts":
        display_recent_workouts(workouts_list)

    elif page == "Posts":
        display_posts(workouts_list)

# This is the starting point for your app. You do not need to change these lines
if __name__ == '__main__':
    display_app_page()
