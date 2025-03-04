#############################################################################
# app.py
#
# This file contains the entrypoint for the app.
#
#############################################################################

import streamlit as st
from modules import display_my_custom_component, display_post, display_genai_advice, display_activity_summary, display_recent_workouts
from data_fetcher import get_user_posts, get_genai_advice, get_user_profile, get_user_sensor_data, get_user_workouts

userId = 'user1'


def display_app_page():

    # """Displays the home page of the app."""
    # st.title('Welcome to SDS!')
    #     value = st.text_input('Enter your name')
    # display_my_custom_component(value)

# Fetch user profile and workouts 
    user_id = 'user1'  
    user_profile = get_user_profile(user_id)  
    workouts_list = get_user_workouts(user_id)  

    # Display user profile information
    st.subheader(f"Hello, {user_profile['full_name']}!")  # Line written by Gemini
    st.image(user_profile['profile_image'], width=100)  # Line written by Gemini

    # Display activity summary
    display_activity_summary(workouts_list) #re-render with new time_frame
    

    # Fetch and display GenAI advice
    genai_advice = get_genai_advice(userId)
    display_genai_advice(genai_advice['timestamp'], genai_advice['content'], genai_advice.get('image'))




# This is the starting point for your app. You do not need to change these lines
if __name__ == '__main__':
    display_app_page()
