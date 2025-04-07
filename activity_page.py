import streamlit as st
import pandas as pd
import altair as alt
from data_fetcher import get_user_workouts, get_user_profile, get_user_sensor_data
from datetime import datetime, timedelta
from modules import display_activity_summary
import uuid
from google.cloud import bigquery


def check_recent_similar_post(user_id, content, hours=24):
    """Check if the user has posted similar content in the last specified hours"""
    client = bigquery.Client(project='section-a6-dream-team')
    
    # Calculate the timestamp for comparison (current time minus hours)
    time_threshold = (datetime.utcnow() - timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')
    
    # Query to check for similar posts
    query = f"""
    SELECT COUNT(*) as count
    FROM `section-a6-dream-team.ISE.Posts`
    WHERE AuthorId = '{user_id}'
    AND Content = '{content}'
    AND Timestamp > '{time_threshold}'
    """
    
    query_job = client.query(query)
    results = query_job.result()
    
    for row in results:
        return row.count > 0
    
    return False


def insert_post_into_posts_table(author_id, content, image_url=None):
    # Ensure this is always the current user (user1)
    # This is a safeguard in case author_id is passed incorrectly
    author_id = "user1"  # Force the author to be user1
    
    # Check if a similar post exists
    if check_recent_similar_post(author_id, content):
        st.warning("You've already shared a similar post in the last 24 hours!")
        return False
    
    client = bigquery.Client(project='section-a6-dream-team')  
    table_id = "section-a6-dream-team.ISE.Posts"  

    post_id = str(uuid.uuid4()) 
    timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S') 

    rows_to_insert = [{
        "PostId": post_id,
        "AuthorId": author_id,
        "Timestamp": timestamp,
        "ImageUrl": image_url if image_url else None,
        "Content": content
    }]

    errors = client.insert_rows_json(table_id, rows_to_insert)  

    if not errors:
        st.success("Post shared successfully!")
        return True
    else:
        st.error(f"Error sharing post: {errors}")
        return False


def activity_page(user_id = None):
    if user_id is None: 
        st.warning("There is no user being selected. Please log or select a user.")
        return 

    st.header("Activity Summary")
    workouts_list = get_user_workouts(user_id)
    display_activity_summary(workouts_list)  

    recent_workouts = workouts_list[:3]
    for workout in recent_workouts:

        sensor_data = get_user_sensor_data(user_id, workout['workout_id'])

        if sensor_data:
            st.subheader(f"Sensor Data for {workout['workout_id']}")

            sensor_df = pd.DataFrame(sensor_data)
            sensor_df['timestamp'] = pd.to_datetime(sensor_df['timestamp']) 

            sensor_df = sensor_df.tail(50)
            scatter_plot = alt.Chart(sensor_df).mark_point().encode(
                x='timestamp:T', 
                y='data:Q',     
                color='sensor_type:N',
                tooltip=['timestamp:T', 'data:Q', 'sensor_type:N']  
            ).properties(
                width=800,  
                height=500,  
                title='Sensor Data Over Time'
            ).interactive()  
            st.altair_chart(scatter_plot, use_container_width=True) 


    st.header("Share Your Achievement")
    
    # Create a container for the share UI
    share_container = st.container()
    
    with share_container:
        # Add a more descriptive button and explanation
        st.write("Share your step count with the community!")
        
        # Get current steps for display
        total_steps = sum(workout['steps'] for workout in workouts_list)
        st.write(f"Current steps: {total_steps}")
        
        # Add a button with clearer call to action
        if st.button("Share My Steps"):
            content = f"Look at this! I walked {total_steps} steps today!" 
            success = insert_post_into_posts_table(user_id, content)
            
            # Only show this if the post was successful
            if success:
                st.write("Your achievement has been shared with the community!")


if __name__ == '__main__':
    test_user_id = "user1"
    activity_page(test_user_id)
