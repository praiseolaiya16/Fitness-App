import streamlit as st
from modules import display_my_custom_component, display_post, display_genai_advice, display_activity_summary, display_recent_workouts
from data_fetcher import get_user_posts, get_genai_advice, get_user_profile, get_user_sensor_data, get_user_workouts
from community_page import *
from activity_page import activity_page 

def display_user_profile(user_id):
    try:
        user_profile = get_user_profile(user_id)
        st.subheader("User Profile")
        st.image(user_profile['profile_image'], width=100)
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
        ["Community", "GenAI Advice", "Recent Workouts", "Posts", "Activity Page", "User Profile"]  # Added User Profile
    )

    user_id = "user1"
    user_profile = get_user_profile(user_id)
    workouts_list = get_user_workouts(user_id)

    if page == "Community":
        display_community_page(user_id, user_profile, workouts_list)

        if st.button("View Profile"):
            display_user_profile(user_id)

    elif page == "GenAI Advice":
        genai_advice = get_genai_advice(user_id)
        display_genai_advice(
            genai_advice["timestamp"], genai_advice["content"], genai_advice.get("image")
        )

    elif page == "Recent Workouts":
        display_recent_workouts(workouts_list)

    elif page == "Posts":
        user_posts = get_user_posts(user_id)

        for post in user_posts:
            post_user_id = post['user_id']
            user_data = get_user_profile(post_user_id)
            post_image = post.get('image', "https://via.placeholder.com/400x300")  # Placeholder if image doesn't exist
            
            display_post(
                username=user_data.get('full_name', 'Unknown User'),
                user_image=user_data.get('profile_image', 'https://via.placeholder.com/40'),
                timestamp=post['timestamp'],
                content=post['content'],
                post_image=post_image
            )

    elif page == "Activity Page":
        activity_page(user_id)

    elif page == "User Profile":
        display_user_profile(user_id)

if __name__ == '__main__':
    display_app_page()
