import streamlit as st
from modules import display_activity_summary, display_recent_workouts, display_post
from data_fetcher import get_user_workouts, get_user_profile, insert_post

user_id = 'user1'

def display_activity_page():
    st.title("🚴 My Activity")

    # Fetch user data and workouts
    workouts = get_user_workouts(user_id)
    profile = get_user_profile(user_id)

    # Display the most recent 3 workouts
    st.subheader("Recent Workouts")
    display_recent_workouts(workouts[:3])

    # Display activity summary
    st.subheader("Activity Summary")
    display_activity_summary(workouts)

    # Share a stat as a post
    st.subheader("📣 Share a stat with your friends")
    share_option = st.selectbox(
        "Select a stat to share:",
        options=["Steps", "Distance", "Calories Burned"]
    )

    if st.button("Share it!"):
        last_workout = workouts[0] if workouts else None
        if last_workout:
            if share_option == "Steps":
                value = last_workout['steps']
                stat_text = f"Look at this, I walked {value} steps today!"
            elif share_option == "Distance":
                value = last_workout['distance']
                stat_text = f"I covered {value} km in my workout today!"
            else:
                value = last_workout['calories_burned']
                stat_text = f"I burned {value} calories today during my workout!"

            # Insert the post (mocked backend function)
            insert_post(
                user_id=user_id,
                timestamp=last_workout['end_timestamp'],
                content=stat_text,
                image=None  # Optional: Add image if desired
            )

            st.success("✅ Shared with the community!")
        else:
            st.warning("No workout data available to share.")

if __name__ == '__main__':
    display_activity_page()
