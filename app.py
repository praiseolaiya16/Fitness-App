import streamlit as st
import pandas as pd
from modules import display_my_custom_component, display_post, display_genai_advice, display_activity_summary, display_recent_workouts
from data_fetcher import get_user_posts, get_genai_advice, get_user_profile, get_user_sensor_data, get_user_workouts
from community_page import *
from activity_page import activity_page
from sleep_dashboard import display_sleep_dashboard
from map_feature.journey_feature import journey_feature
from wellness_page import wellness_page 

def display_user_profile(user_id):
    try:
        user_profile = get_user_profile(user_id)
        st.subheader("User Profile")
        st.image(user_profile['profile_image'], width=500)
        st.write(f"**Full Name:** {user_profile['full_name']}")
        st.write(f"**Username:** {user_profile['username']}")
        st.write(f"**Date of Birth:** {user_profile['date_of_birth']}")

        if user_profile['friends']:
            unique_friends = set(user_profile['friends'])
            friends_profiles = [get_user_profile(friend) for friend in unique_friends]
            friends_names = [friend_profile['full_name'] for friend_profile in friends_profiles]
            st.write(f"**Friends List:** {', '.join(friends_names)}")
        else:
            st.write(f"**Friends List:** No friends yet")

    except Exception as e:
        st.error(f"Error displaying user profile: {e}")

def display_app_page():
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Home", "GenAI Advice", "Recent Workouts", "Posts", "Activity", "User Profile", "Sleep Dashboard", "Wellness", "Journey"]
    )

    user_id = "user1"
    user_profile = get_user_profile(user_id)
    workouts_list = get_user_workouts(user_id)

    if page == "Home":
        display_community_page(user_id, user_profile, workouts_list)

    elif page == "GenAI Advice":
        genai_advice = get_genai_advice(user_id)
        display_genai_advice(
            genai_advice["timestamp"], genai_advice["content"], genai_advice.get("image")
        )

    elif page == "Recent Workouts":
        display_recent_workouts(workouts_list)

    elif page == "Posts":
        user_posts = get_user_posts(user_id)

        if not user_posts:
            st.info("You haven't created any posts yet. Go to the Activity page to share your achievements!")

        for post in user_posts:
            user_data = get_user_profile(user_id)
            post_image = post.get('image', "https://via.placeholder.com/400x300")

            display_post(
                username=user_data.get('full_name', 'Unknown User'),
                user_image=user_data.get('profile_image', 'https://via.placeholder.com/40'),
                timestamp=post['timestamp'],
                content=post['content'],
                post_image=post_image
            )

    elif page == "Activity":
        activity_page(user_id)

    elif page == "User Profile":
        display_user_profile(user_id)

    elif page == "Sleep Dashboard":
        sleep_data = pd.DataFrame({
            "date": pd.date_range(start="2025-04-01", periods=10),
            "hours": [6.5, 7, 8, 5, 7.5, 6, 7, 8, 7.2, 6.8],
            "quality": ["Good", "Fair", "Good", "Poor", "Good", "Fair", "Good", "Good", "Fair", "Good"]
        })
        display_sleep_dashboard(sleep_data)
    
    elif page == "Wellness":
        wellness_page(user_id)
        
    elif page == "Journey":
        journey_feature()

if __name__ == '__main__':
    display_app_page()