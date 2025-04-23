def display_compact_profile(user_profile):
    st.markdown(
        """
        <style>
        .profile-container {
            border: 1px solid #e6e6e6;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            background-color: white;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown('<div class="profile-container">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image(user_profile['profile_image'], width=100)
    
    with col2:
        st.subheader(user_profile['full_name'])
        st.caption(f"@{user_profile['username']}")
    
    st.markdown('</div>', unsafe_allow_html=True)
import streamlit as st
st.set_page_config(
    page_title="Dream Fit ✨",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd
from modules import display_my_custom_component, display_post, display_genai_advice, display_activity_summary, display_recent_workouts
from data_fetcher import get_user_posts, get_genai_advice, get_user_profile, get_user_sensor_data, get_user_workouts
from community_page import display_community_page
from activity_page import activity_page
from sleep_dashboard import display_sleep_dashboard
from map_feature.journey_feature import journey_feature
from wellness_page import wellness_page


def apply_custom_css():
    st.markdown("""
    <style>
    /* Main color theme */
    :root {
        --primary-color: #0066FF;
        --secondary-color: #0055CC;
        --background-color: #F8F9FA;
        --text-color: #333333;
        --light-accent: #E6F0FF;
    }
    
    /* Header styling */
    .stApp header {
        background-color: var(--primary-color);
        color: white;
    }
    
    /* Main page background */
    .stApp {
        background-color: var(--background-color);
    }
    
    /* Card styling */
    .card {
        background-color: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    
    /* Profile card */
    .profile-card {
        background-color: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    
    /* Advice card */
    .advice-card {
        background-color: var(--light-accent);
        border-left: 4px solid var(--primary-color);
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 20px;
    }
    
    /* Welcome header */
    .welcome-header {
        color: var(--primary-color);
        font-size: 28px;
        font-weight: bold;
        margin-bottom: 20px;
    }
    
    /* Section headers */
    .section-header {
        color: var(--primary-color);
        font-size: 20px;
        font-weight: bold;
        margin-bottom: 10px;
        border-bottom: 2px solid var(--primary-color);
        padding-bottom: 5px;
    }
    
    /* Stats container */
    .stats-container {
        display: flex;
        justify-content: space-around;
        margin: 20px 0;
    }
    
    /* Stat item */
    .stat-item {
        text-align: center;
        background-color: white;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        min-width: 100px;
    }
    
    /* Stat value */
    .stat-value {
        font-size: 24px;
        font-weight: bold;
        color: var(--primary-color);
    }
    
    /* Stat label */
    .stat-label {
        font-size: 14px;
        color: var(--text-color);
    }
    
    /* Button styling */
    .stButton>button {
        background-color: var(--primary-color);
        color: white;
        border-radius: 20px;
        border: none;
        padding: 5px 15px;
    }
    
    .stButton>button:hover {
        background-color: var(--secondary-color);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: var(--primary-color);
    }
    
    .sidebar .sidebar-content {
        background-color: var(--primary-color);
    }
    </style>
    """, unsafe_allow_html=True)

def display_compact_profile(user_profile):
    """Display user profile card for the homepage"""
    st.markdown('<div class="profile-card">', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 3])
    with col1:
        st.image(user_profile['profile_image'], width=100)
    
    with col2:
        st.markdown(f"<h2>{user_profile['full_name']}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p>@{user_profile['username']}</p>", unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_home_stats(workouts_list):
    if not workouts_list:
        return
    
    total_steps = sum(workout['steps'] for workout in workouts_list)
    total_distance = sum(workout['distance'] for workout in workouts_list)
    total_calories = sum(workout['calories_burned'] for workout in workouts_list)
    
    st.markdown('<div class="section-header">Your Fitness Summary</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Steps",
            value=f"{total_steps:,}",
            delta="+4,250 today",
            delta_color="normal"
        )
        
    with col2:
        st.metric(
            label="Distance",
            value=f"{total_distance:.1f} miles",
            delta="+2.3 today", 
            delta_color="normal"
        )
        
    with col3:
        st.metric(
            label="Calories",
            value=f"{total_calories:,}",
            delta="+320 today",
            delta_color="normal"
        )
    
    # progress chart using progress bar
    st.markdown("### Daily Goals Progress")
    st.progress(min(1.0, total_steps / 25000), text=f"Steps: {int(min(100, total_steps / 25000 * 100))}% of daily goal")
    st.progress(min(1.0, total_calories / 2000), text=f"Calories: {int(min(100, total_calories / 2000 * 100))}% of daily goal")
    st.progress(min(1.0, total_distance / 20), text=f"Distance: {int(min(100, total_distance / 20 * 100))}% of daily goal")
    
    # donut chart for activity distribution
    st.markdown("### Activity Distribution")
    
    import plotly.graph_objects as go
    import pandas as pd

    activities = ['Running', 'Walking', 'Cycling', 'Other']
    values = [45, 30, 15, 10]  # percentage distribution
    

    fig = go.Figure(data=[go.Pie(
        labels=activities,
        values=values,
        hole=.6, 
        marker_colors=['#0066FF', '#4CAF50', '#FF6B6B', '#FFC107']
    )])
    
    fig.update_layout(
        margin=dict(t=0, b=0, l=0, r=0),
        height=300,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5
        ),
        annotations=[dict(
            text='Activities',
            showarrow=False,
            font_size=16,
            x=0.5,
            y=0.5
        )]
    )
    
    st.plotly_chart(fig, use_container_width=True)

def display_home_advice(genai_advice):
    """Display GenAI advice in a card on the homepage """
    st.markdown('<div class="section-header">Today\'s Fitness Advice</div>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <style>
        .advice-container {
            background-color: #E6F0FF;
            border-left: 4px solid #0066FF;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
        }
        .advice-emoji {
            font-size: 24px;
            margin-right: 10px;
            display: inline-block;
        }
        .advice-content {
            font-style: italic;
            color: #333;
        }
        .advice-timestamp {
            font-size: 0.8em;
            color: #666;
            margin-top: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown(
        f"""
        <div class="advice-container">
            <div>
                <span class="advice-emoji">☀️</span>
                <span class="advice-content">{genai_advice["content"]}</span>
            </div>
            <div class="advice-timestamp">
                <span>⏱️ Generated: {genai_advice["timestamp"]}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    if genai_advice.get("image"):
        st.image(genai_advice["image"], use_container_width=True)

def display_recent_highlights(workouts_list, limit=3):
    """Display a few recent workout highlights with Streamlit components"""
    if not workouts_list:
        return
    
    st.markdown('<div class="section-header">Recent Highlights</div>', unsafe_allow_html=True)
    
    recent_workouts = workouts_list[:limit]

    workout_images = [
        "https://images.pexels.com/photos/1552249/pexels-photo-1552249.jpeg?auto=compress&cs=tinysrgb&w=600",  # Running
        "https://images.pexels.com/photos/841130/pexels-photo-841130.jpeg?auto=compress&cs=tinysrgb&w=600",    # Yoga
        "https://images.pexels.com/photos/2261485/pexels-photo-2261485.jpeg?auto=compress&cs=tinysrgb&w=600",  # Weights
        "https://images.pexels.com/photos/1954524/pexels-photo-1954524.jpeg?auto=compress&cs=tinysrgb&w=600",  # Jogging
        "https://images.pexels.com/photos/136404/pexels-photo-136404.jpeg?auto=compress&cs=tinysrgb&w=600",    # Cycling
        "https://images.pexels.com/photos/3768916/pexels-photo-3768916.jpeg?auto=compress&cs=tinysrgb&w=600",  # Swimming
    ]
    
    for idx, workout in enumerate(recent_workouts):
        st.markdown("---")
        date_str = workout['start_timestamp'].split()[0] if ' ' in workout['start_timestamp'] else workout['start_timestamp']
        
        # workout duration in minutes
        start_time = workout['start_timestamp']
        end_time = workout['end_timestamp']
        try:
            from datetime import datetime
            start = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
            end = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            duration_minutes = int((end - start).total_seconds() / 60)
        except:
            duration_minutes = 45  # Fallback duration if parsing fails added by ClaudeAI
        
        col1, col2 = st.columns([1, 3])
        
        with col1:
            image_url = workout_images[idx % len(workout_images)]
            st.image(image_url, width=100)
        
        with col2:
            st.subheader(f"Workout on {date_str}")
            st.metric("Steps", f"{workout['steps']:,}")
            st.metric("Calories", f"{workout['calories_burned']:,}")
            st.metric("Duration", f"{duration_minutes} min")
            
            st.caption("Workout Progress")
            
            steps_goal = 10000
            calories_goal = 800
            
            steps_progress = min(1.0, workout['steps'] / steps_goal)
            calories_progress = min(1.0, workout['calories_burned'] / calories_goal)
            
            st.progress(steps_progress, text=f"Steps: {int(steps_progress * 100)}% of daily goal")
            st.progress(calories_progress, text=f"Calories: {int(calories_progress * 100)}% of daily goal")

            st.caption(f"🏃 Distance: {workout['distance']:.1f} miles • ⏱️ Pace: {workout['distance']/duration_minutes*60:.1f} mph")
    
    if st.button("View All Workouts", key="view_all_workouts"):
        st.session_state['page'] = "Recent Workouts"

def display_home_page(user_id, user_profile, workouts_list):
    """Display the redesigned homepage with user profile and GenAI advice"""
    genai_advice = get_genai_advice(user_id)
    
    st.markdown(
        f"""
        <div style="font-size: 28px; font-weight: bold; color: #0066FF; margin-bottom: 20px;">
            Hello, {user_profile["full_name"]}!
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        display_home_stats(workouts_list)
        
        display_recent_highlights(workouts_list)
    
    with col2:
        display_compact_profile(user_profile)
       
        display_home_advice(genai_advice)
        
        st.markdown('<div class="section-header">Friends</div>', unsafe_allow_html=True)
        
        st.markdown(
            """
            <style>
            .friend-container {
                border: 1px solid #e6e6e6;
                border-radius: 10px;
                padding: 10px;
                margin-bottom: 10px;
                background-color: white;
            }
            .friend-img {
                width: 40px;
                height: 40px;
                border-radius: 50%;
                margin-right: 10px;
                object-fit: cover;
            }
            .friend-name {
                display: inline-block;
                vertical-align: middle;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
        
        if user_profile['friends']:
            for friend_id in set(user_profile['friends']):
                friend_profile = get_user_profile(friend_id)
                st.markdown(
                    f"""
                    <div class="friend-container">
                        <img src="{friend_profile['profile_image']}" class="friend-img">
                        <span class="friend-name">{friend_profile['full_name']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("Add friends to see their activities!")

def display_user_profile(user_id):
    try:
        user_profile = get_user_profile(user_id)
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.image(user_profile['profile_image'], width=200)
        
        with col2:
            st.markdown(f"<h1>{user_profile['full_name']}</h1>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Username:</strong> @{user_profile['username']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Date of Birth:</strong> {user_profile['date_of_birth']}</p>", unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="section-header">Friends</div>', unsafe_allow_html=True)
        
        if user_profile['friends']:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            
            unique_friends = set(user_profile['friends'])
            friend_cols = st.columns(3)
            
            for i, friend_id in enumerate(unique_friends):
                friend_profile = get_user_profile(friend_id)
                with friend_cols[i % 3]:
                    st.markdown(f"""
                    <div style="display: flex; align-items: center; margin-bottom: 20px;">
                        <img src="{friend_profile['profile_image']}" style="width: 50px; height: 50px; border-radius: 50%; margin-right: 10px;">
                        <div>
                            <div style="font-weight: bold;">{friend_profile['full_name']}</div>
                            <div style="font-size: 0.8em;">@{friend_profile['username']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No friends yet")

    except Exception as e:
        st.error(f"Error displaying user profile: {e}")

def display_app_page():
    if 'page' not in st.session_state:
        st.session_state['page'] = "Home 🏚️"

    user_id = "user1"
    user_profile = get_user_profile(user_id)
    
    st.sidebar.markdown(f"""
    <div style="display: flex; align-items: center; margin-bottom: 20px; padding: 10px; background-color: rgba(255,255,255,0.1); border-radius: 10px;">
        <img src="{user_profile['profile_image']}" style="width: 40px; height: 40px; border-radius: 50%; margin-right: 10px;">
        <div>
            <div style="color: white; font-weight: bold;">{user_profile['full_name']}</div>
            <div style="color: rgba(255,255,255,0.8); font-size: 0.8em;">@{user_profile['username']}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    navigation_options = [
        "Home 🏚️", 
        "Activity 📈", 
        "Recent Workouts 🔥", 
        "Posts 🗨️", 
        "User Profile 🌟", 
        "Sleep Dashboard 💤", 
        "Wellness 💠", 
        "Journey 🛣️"
    ]
    
    selected_page = st.sidebar.radio("Navigation", navigation_options, index=navigation_options.index(st.session_state['page']) if st.session_state['page'] in navigation_options else 0)
    st.session_state['page'] = selected_page
    
    workouts_list = get_user_workouts(user_id)

    if st.session_state['page'] == "Home 🏚️":
        display_home_page(user_id, user_profile, workouts_list)
    
    elif st.session_state['page'] == "Recent Workouts 🔥":
        display_recent_workouts(workouts_list)
    
    elif st.session_state['page'] == "Posts 🗨️":
        # Clear displayed posts cache --added by ClaudeAI
        if "displayed_post_ids" in st.session_state:
            del st.session_state["displayed_post_ids"]
            
        user_posts = get_user_posts(user_id)

        if not user_posts:
            st.info("You haven't created any posts yet. Go to the Activity page to share your achievements!")
        else:
            st.markdown('<div class="section-header">Your Posts</div>', unsafe_allow_html=True)
            
            # Debug to verify posts are available
            st.write(f"Number of posts found: {len(user_posts)}")
            
            for i, post in enumerate(user_posts):
                with st.container():
                    st.markdown(f"<div style='padding: 10px; background-color: rgba(255,255,255,0.05); border-radius: 10px; margin-bottom: 15px;'>", unsafe_allow_html=True)
                    display_post(
                        username=post['username'],
                        user_image=post['user_image'],
                        timestamp=post['timestamp'],
                        content=post['content'],
                        post_image=post['image'],
                        post_id=f"unique_post_{i}_{user_id}"
                    )
                    st.markdown("</div>", unsafe_allow_html=True)
    
    elif st.session_state['page'] == "Activity 📈":
        activity_page(user_id)
    
    elif st.session_state['page'] == "User Profile 🌟":
        display_user_profile(user_id)
    
    elif st.session_state['page'] == "Sleep Dashboard 💤":
        display_sleep_dashboard(user_id)
    
    elif st.session_state ['page'] == "Wellness 💠":
        wellness_page(user_id)
    
    elif st.session_state['page'] == "Journey 🛣️":
        journey_feature()

if __name__ == '__main__':
    display_app_page()