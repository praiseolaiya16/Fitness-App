import streamlit as st
import pandas as pd
import altair as alt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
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
    """Insert a new post into the Posts table"""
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
    """Main function for the activity page"""
    # Initialize session state for workout selection if not already present
    if 'selected_workout_id' not in st.session_state:
        st.session_state['selected_workout_id'] = None
        
    if user_id is None: 
        st.warning("There is no user being selected. Please log or select a user.")
        return 
    
    # Custom CSS for modern UI
    st.markdown("""
    <style>
    .activity-header {
        color: #0066FF;
        font-size: 32px;
        font-weight: 600;
        margin-bottom: 20px;
        padding-bottom: 10px;
        border-bottom: 2px solid #E6F0FF;
    }
    .metric-card {
        background-color: white;
        border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
        padding: 20px;
        text-align: center;
        transition: transform 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 15px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 36px;
        font-weight: 700;
        color: #0066FF;
        margin: 10px 0;
    }
    .metric-label {
        font-size: 14px;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .section-header {
        color: #0066FF;
        font-size: 22px;
        font-weight: 600;
        margin: 30px 0 15px 0;
    }
    .chart-container {
        background-color: white;
        border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
        padding: 20px;
        margin-bottom: 25px;
    }
    .share-container {
        background-color: white;
        border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
        padding: 30px;
        margin-top: 30px;
        text-align: center;
    }
    .share-header {
        color: #0066FF;
        font-size: 24px;
        font-weight: 600;
        margin-bottom: 15px;
    }
    .share-description {
        color: #666;
        font-size: 16px;
        margin-bottom: 20px;
    }
    .share-button {
        background-color: #0066FF;
        color: white;
        padding: 10px 25px;
        border-radius: 50px;
        border: none;
        font-weight: 600;
        cursor: pointer;
        transition: background-color 0.3s ease;
    }
    .share-button:hover {
        background-color: #0055CC;
    }
    .stButton>button {
        background-color: #0066FF;
        color: white;
        border-radius: 50px;
        border: none;
        padding: 10px 25px;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    .stButton>button:hover {
        background-color: #0055CC;
    }
    .goals-container {
        margin: 20px 0;
    }
    .sensor-header {
        color: #0066FF;
        font-size: 20px;
        font-weight: 600;
        margin: 15px 0;
    }
    .data-available {
        font-size: 12px;
        color: #4CAF50;
        background-color: rgba(76, 175, 80, 0.1);
        padding: 2px 8px;
        border-radius: 10px;
        margin-top: -15px;
        margin-bottom: 15px;
    }
    .no-data {
        font-size: 12px;
        color: #FF6B6B;
        background-color: rgba(255, 107, 107, 0.1);
        padding: 2px 8px;
        border-radius: 10px;
        margin-top: -15px;
        margin-bottom: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Get user profile for display
    user_profile = get_user_profile(user_id)

    # Page title with custom styling and user information
    st.markdown(f"<h1 class='activity-header'>Activity Dashboard for {user_profile['full_name']}</h1>", unsafe_allow_html=True)
    
    # Fetch user's workouts
    workouts_list = get_user_workouts(user_id)

    # Display activity summary using the imported function
    display_activity_summary(workouts_list)
    
    # First check if there are any workouts to display
    if not workouts_list:
        st.info("No workout data available. Once you start logging workouts, you'll see your activity summary here.")
        return
    
    # Calculate total metrics
    total_steps = sum(workout['steps'] for workout in workouts_list)
    total_distance = sum(workout['distance'] for workout in workouts_list)
    total_calories = sum(workout['calories_burned'] for workout in workouts_list)
    
    # Key metrics section with modern cards
    st.markdown("<h2 class='section-header'>Your Activity Summary</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Total Steps</div>
            <div class='metric-value'>{total_steps:,}</div>
            <div style='color: #4CAF50; font-size: 14px;'>↑ 12% from last week</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Distance</div>
            <div class='metric-value'>{total_distance:.1f} mi</div>
            <div style='color: #4CAF50; font-size: 14px;'>↑ 3.2 miles today</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Calories</div>
            <div class='metric-value'>{total_calories:,}</div>
            <div style='color: #4CAF50; font-size: 14px;'>↑ 250 today</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Goals progress section
    st.markdown("<h2 class='section-header'>Daily Goals Progress</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
    
    # Create goals data
    goals_data = {
        'Goal': ['Steps', 'Distance', 'Calories'],
        'Current': [total_steps, total_distance, total_calories],
        'Target': [25000, 20, 2000],
        'Percentage': [min(100, (total_steps / 25000) * 100), 
                        min(100, (total_distance / 20) * 100), 
                        min(100, (total_calories / 2000) * 100)]
    }
    
    # Create a better-looking progress bar chart with Plotly
    fig = go.Figure()
    
    colors = ['#0066FF', '#4CAF50', '#FF6B6B']
    
    for i, goal in enumerate(goals_data['Goal']):
        fig.add_trace(go.Bar(
            y=[goal],
            x=[goals_data['Percentage'][i]],
            orientation='h',
            marker=dict(color=colors[i], line=dict(width=0)),
            hoverinfo='text',
            hovertext=f"{goals_data['Current'][i]:,} / {goals_data['Target'][i]:,} ({goals_data['Percentage'][i]:.1f}%)",
            name=goal
        ))
    
    fig.update_layout(
        title='',
        height=250,
        margin=dict(l=0, r=0, t=30, b=0),
        yaxis=dict(
            showgrid=False,
            showline=False,
            showticklabels=True,
            tickfont=dict(size=14, color='#666')
        ),
        xaxis=dict(
            showgrid=False,
            showline=False,
            showticklabels=False,
            range=[0, 100],
            zeroline=False,
        ),
        barmode='group',
        bargap=0.15,
        uniformtext=dict(mode='hide', minsize=10),
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    # Add percentage labels at the end of each bar
    for i, goal in enumerate(goals_data['Goal']):
        fig.add_annotation(
            x=goals_data['Percentage'][i],
            y=goal,
            text=f"{goals_data['Percentage'][i]:.0f}%",
            showarrow=False,
            font=dict(size=14, color="white"),
            bgcolor=colors[i],
            borderpad=4,
            opacity=0.8,
            xanchor="left" if goals_data['Percentage'][i] < 90 else "right",
            yanchor="middle"
        )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Add text below the chart
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"<div style='text-align: center;'><strong>Steps:</strong> {total_steps:,} / 25,000</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"<div style='text-align: center;'><strong>Distance:</strong> {total_distance:.1f} / 20 miles</div>", unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"<div style='text-align: center;'><strong>Calories:</strong> {total_calories:,} / 2,000</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Activity breakdown chart
    st.markdown("<h2 class='section-header'>Activity Breakdown</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
    
    # Sample data - in a real app, this would come from your user data
    activities = ['Running', 'Walking', 'Cycling', 'Other']
    values = [45, 30, 15, 10]  # percentage distribution
    
    # Create a modern donut chart
    fig = go.Figure(data=[go.Pie(
        labels=activities,
        values=values,
        hole=.6,
        marker_colors=['#0066FF', '#4CAF50', '#FF6B6B', '#FFC107'],
        textinfo='label+percent',
        textfont=dict(size=12),
        insidetextorientation='radial'
    )])
    
    fig.update_layout(
        title_text='',
        annotations=[dict(
            text='Activities',
            x=0.5, y=0.5,
            font_size=16,
            showarrow=False,
            font_color='#333'
        )],
        height=350,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5
        ),
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Workout selection and detailed view
    st.markdown("<h2 class='section-header'>Workout Details</h2>", unsafe_allow_html=True)
    
    # Create a container for the workout selection interface
    st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
    
    # Format workouts for selection
    workout_options = {}
    for workout in workouts_list:
        # Create a more user-friendly display name using date and workout ID
        try:
            workout_date = datetime.strptime(workout['start_timestamp'], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y")
        except:
            workout_date = workout['start_timestamp'].split()[0] if ' ' in workout['start_timestamp'] else workout['start_timestamp']
        
        # Create a display name that includes date and basic metrics
        display_name = f"{workout_date} - {workout['steps']:,} steps, {workout['distance']:.1f} miles"
        workout_options[display_name] = workout['workout_id']
    
    # Create tabs for different workout views
    tab1, tab2 = st.tabs(["Recent Workouts", "All Workouts"])
    
    with tab1:
        if len(workouts_list) > 0:
            # Display recent workouts as cards
            recent_workouts = workouts_list[:3]  # Show 3 most recent workouts
            
            for i, workout in enumerate(recent_workouts):
                try:
                    workout_date = datetime.strptime(workout['start_timestamp'], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y")
                    workout_time = datetime.strptime(workout['start_timestamp'], "%Y-%m-%d %H:%M:%S").strftime("%I:%M %p")
                except:
                    workout_date = workout['start_timestamp'].split()[0] if ' ' in workout['start_timestamp'] else workout['start_timestamp']
                    workout_time = workout['start_timestamp'].split()[1] if ' ' in workout['start_timestamp'] else ""
                
                # Calculate workout duration
                try:
                    start_time = datetime.strptime(workout['start_timestamp'], "%Y-%m-%d %H:%M:%S")
                    end_time = datetime.strptime(workout['end_timestamp'], "%Y-%m-%d %H:%M:%S")
                    duration = end_time - start_time
                    duration_mins = duration.total_seconds() / 60
                except:
                    duration_mins = 45  # Default if unable to calculate
                
                # Create a card for each workout
                st.markdown(f"""
                <div style="background-color: white; border-radius: 10px; padding: 15px; margin-bottom: 15px; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <h3 style="margin: 0; color: #0066FF;">Workout on {workout_date}</h3>
                        <span style="color: #666; font-size: 14px;">{workout_time}</span>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 20px; margin-bottom: 10px;">
                        <div>
                            <div style="font-size: 20px; font-weight: 600; color: #0066FF;">{workout['steps']:,}</div>
                            <div style="font-size: 12px; color: #666; text-transform: uppercase;">Steps</div>
                        </div>
                        <div>
                            <div style="font-size: 20px; font-weight: 600; color: #0066FF;">{workout['distance']:.1f}</div>
                            <div style="font-size: 12px; color: #666; text-transform: uppercase;">Miles</div>
                        </div>
                        <div>
                            <div style="font-size: 20px; font-weight: 600; color: #0066FF;">{workout['calories_burned']:,}</div>
                            <div style="font-size: 12px; color: #666; text-transform: uppercase;">Calories</div>
                        </div>
                        <div>
                            <div style="font-size: 20px; font-weight: 600; color: #0066FF;">{int(duration_mins)}</div>
                            <div style="font-size: 12px; color: #666; text-transform: uppercase;">Minutes</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Add sensor data availability indicator
                has_sensor_data = bool(get_user_sensor_data(user_id, workout['workout_id']))
                if has_sensor_data:
                    st.markdown("<div class='data-available'>Sensor Data Available</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='no-data'>No Sensor Data</div>", unsafe_allow_html=True)
                
                # Show "View Details" button 
                if st.button(f"View Details", key=f"view_details_{i}"):
                    st.session_state['selected_workout_id'] = workout['workout_id']
        else:
            st.info("No recent workouts available.")
    
    with tab2:
        # Dropdown to select a specific workout
        selected_workout_name = st.selectbox(
            "Select a workout to view details",
            options=list(workout_options.keys()),
            index=0 if workout_options else None
        )
        
        if selected_workout_name:
            selected_workout_id = workout_options[selected_workout_name]
            # Store the selected workout ID in session state
            st.session_state['selected_workout_id'] = selected_workout_id
            
            # Show sensor data availability for the selected workout
            has_sensor_data = bool(get_user_sensor_data(user_id, selected_workout_id))
            if has_sensor_data:
                st.markdown("<div class='data-available'>Sensor Data Available</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='no-data'>No Sensor Data</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Display detailed information for the selected workout
    if 'selected_workout_id' in st.session_state and st.session_state['selected_workout_id']:
        selected_workout_id = st.session_state['selected_workout_id']
        
        # Find the selected workout from the list
        selected_workout = next((w for w in workouts_list if w['workout_id'] == selected_workout_id), None)
        
        if selected_workout:
            # Workout details section
            st.markdown(f"<h2 class='section-header'>Workout Details for {selected_workout_id}</h2>", unsafe_allow_html=True)
            st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
            
            # Format dates for display
            try:
                start_date = datetime.strptime(selected_workout['start_timestamp'], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y %I:%M %p")
                end_date = datetime.strptime(selected_workout['end_timestamp'], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y %I:%M %p")
            except:
                start_date = selected_workout['start_timestamp']
                end_date = selected_workout['end_timestamp']
            
            # Create two columns for details
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("<div style='font-weight: 600; color: #666;'>Start Time</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='margin-bottom: 15px;'>{start_date}</div>", unsafe_allow_html=True)
                
                st.markdown("<div style='font-weight: 600; color: #666;'>Steps</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='margin-bottom: 15px;'>{selected_workout['steps']:,}</div>", unsafe_allow_html=True)
                
                st.markdown("<div style='font-weight: 600; color: #666;'>Distance</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='margin-bottom: 15px;'>{selected_workout['distance']:.1f} miles</div>", unsafe_allow_html=True)
            
            with col2:
                st.markdown("<div style='font-weight: 600; color: #666;'>End Time</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='margin-bottom: 15px;'>{end_date}</div>", unsafe_allow_html=True)
                
                st.markdown("<div style='font-weight: 600; color: #666;'>Calories Burned</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='margin-bottom: 15px;'>{selected_workout['calories_burned']:,}</div>", unsafe_allow_html=True)
                
                # Calculate pace
                try:
                    start_time = datetime.strptime(selected_workout['start_timestamp'], "%Y-%m-%d %H:%M:%S")
                    end_time = datetime.strptime(selected_workout['end_timestamp'], "%Y-%m-%d %H:%M:%S")
                    duration = (end_time - start_time).total_seconds() / 3600  # in hours
                    pace = selected_workout['distance'] / duration if duration > 0 else 0
                    
                    st.markdown("<div style='font-weight: 600; color: #666;'>Average Pace</div>", unsafe_allow_html=True)
                    st.markdown(f"<div style='margin-bottom: 15px;'>{pace:.1f} mph</div>", unsafe_allow_html=True)
                except:
                    st.markdown("<div style='font-weight: 600; color: #666;'>Average Pace</div>", unsafe_allow_html=True)
                    st.markdown("<div style='margin-bottom: 15px;'>Not available</div>", unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Sensor data visualization
            sensor_data = get_user_sensor_data(user_id, selected_workout_id)
            
            if sensor_data:
                st.markdown(f"<h2 class='section-header'>Sensor Data</h2>", unsafe_allow_html=True)
                st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
                
                # Add debugging info (collapsible)
                st.markdown("<details><summary>Debug Information</summary>", unsafe_allow_html=True)
                st.write(f"Retrieved {len(sensor_data)} sensor data points for workout ID: {selected_workout_id}")
                st.write(f"User ID: {user_id}")
                
                sensor_df = pd.DataFrame(sensor_data)
                sensor_df['timestamp'] = pd.to_datetime(sensor_df['timestamp'])
                
                sensor_types = sensor_df['sensor_type'].unique().tolist() if not sensor_df.empty else []
                st.write(f"Available sensor types: {sensor_types}")
                st.markdown("</details>", unsafe_allow_html=True)
                
                # Create selector for different sensor types
                available_sensors = sensor_df['sensor_type'].unique()
                
                if len(available_sensors) > 1:
                    selected_sensor = st.selectbox(
                        "Select sensor type to view",
                        options=["All"] + list(available_sensors),
                        index=0
                    )
                else:
                    selected_sensor = "All"
                
                # Filter data based on selection
                if selected_sensor != "All":
                    filtered_df = sensor_df[sensor_df['sensor_type'] == selected_sensor]
                else:
                    filtered_df = sensor_df
                
                # Create a more visually appealing scatter plot with Plotly
                fig = px.scatter(
                    filtered_df, 
                    x='timestamp', 
                    y='data',
                    color='sensor_type',
                    color_discrete_map={
                        'heart_rate': '#FF6B6B',  # Red for heart rate
                        'step_count': '#4CAF50',  # Green for steps
                        'temperature': '#FFC107',  # Yellow/amber for temperature
                        'altitude': '#9C27B0',    # Purple for altitude
                        'speed': '#2196F3'         # Blue for speed
                    },
                    size_max=10,
                    opacity=0.8,
                    labels={
                        'timestamp': 'Time',
                        'data': 'Value',
                        'sensor_type': 'Sensor Type'
                    },
                    title='',
                    hover_data={
                        'timestamp': '|%H:%M:%S',
                        'data': True,
                        'sensor_type': True
                    }
                )
                
                # Add trend lines
                for sensor in filtered_df['sensor_type'].unique():
                    subset = filtered_df[filtered_df['sensor_type'] == sensor]
                    fig.add_trace(
                        go.Scatter(
                            x=subset['timestamp'],
                            y=subset['data'],
                            mode='lines',
                            line=dict(width=2, dash='dash'),
                            opacity=0.5,
                            name=f"{sensor} trend",
                            showlegend=False
                        )
                    )
                
                fig.update_layout(
                    height=500,
                    margin=dict(l=0, r=0, t=30, b=0),
                    xaxis=dict(
                        showgrid=True,
                        gridcolor='rgba(0,0,0,0.05)',
                        title=dict(
                            text='Time',
                            font=dict(size=14, color='#666')
                        )
                    ),
                    yaxis=dict(
                        showgrid=True,
                        gridcolor='rgba(0,0,0,0.05)',
                        title=dict(
                            text='Sensor Reading',
                            font=dict(size=14, color='#666')
                        )
                    ),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1
                    ),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Create combined visualization with trends if we have enough data
                if not filtered_df.empty and len(filtered_df) > 5:
                    st.markdown("<h3 style='color: #0066FF; font-size: 18px; margin-top: 20px;'>Advanced Sensor Analysis</h3>", unsafe_allow_html=True)
                    
                    # Create a subplot with 2 rows
                    fig_combined = make_subplots(
                        rows=2, cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.1,
                        subplot_titles=("Sensor Readings", "Trend Analysis")
                    )
                    
                    # Add scatter plot to first subplot
                    for sensor in filtered_df['sensor_type'].unique():
                        subset = filtered_df[filtered_df['sensor_type'] == sensor]
                        fig_combined.add_trace(
                            go.Scatter(
                                x=subset['timestamp'], 
                                y=subset['data'],
                                mode='markers',
                                name=sensor,
                                marker=dict(
                                    size=8,
                                    opacity=0.7,
                                    line=dict(width=1)
                                )
                            ),
                            row=1, col=1
                        )
                    
                    # Add trend lines to second subplot
                    for sensor in filtered_df['sensor_type'].unique():
                        subset = filtered_df[filtered_df['sensor_type'] == sensor]
                        # Use rolling mean for smoother trend
                        subset = subset.sort_values('timestamp')
                        if len(subset) > 5:  # Only show trend if enough data points
                            subset['rolling_mean'] = subset['data'].rolling(window=min(5, len(subset)//2 or 1)).mean()
                            fig_combined.add_trace(
                                go.Scatter(
                                    x=subset['timestamp'],
                                    y=subset['rolling_mean'],
                                    mode='lines',
                                    name=f"{sensor} trend",
                                    line=dict(width=3)
                                ),
                                row=2, col=1
                            )
                    
                    # Update layout
                    fig_combined.update_layout(
                        height=600,
                        margin=dict(l=10, r=10, t=40, b=10),
                        legend=dict(
                            orientation="h",
                            yanchor="bottom",
                            y=1.02,
                            xanchor="right",
                            x=1
                        ),
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    
                    # Update y-axes
                    fig_combined.update_yaxes(
                        title="Sensor Reading",
                        gridcolor='rgba(0,0,0,0.05)',
                        row=1, col=1
                    )
                    fig_combined.update_yaxes(
                        title="Trend Value",
                        gridcolor='rgba(0,0,0,0.05)',
                        row=2, col=1
                    )
                    
                    # Update x-axes
                    fig_combined.update_xaxes(
                        title="",
                        gridcolor='rgba(0,0,0,0.05)',
                        showticklabels=False,
                        row=1, col=1
                    )
                    fig_combined.update_xaxes(
                        title="Time",
                        gridcolor='rgba(0,0,0,0.05)',
                        row=2, col=1
                    )
                    
                    st.plotly_chart(fig_combined, use_container_width=True)
                    
                # Statistics display section
                if filtered_df.shape[0] > 0:
                    st.markdown("<h3 style='color: #0066FF; font-size: 18px; margin-top: 20px;'>Sensor Statistics</h3>", unsafe_allow_html=True)
                    
                    # Group statistics by sensor type for better context
                    if selected_sensor == "All" and len(available_sensors) > 1:
                        for sensor in available_sensors:
                            sensor_subset = sensor_df[sensor_df['sensor_type'] == sensor]
                            
                            st.markdown(f"<div style='font-weight: 600; margin-top: 10px; color: #0066FF;'>{sensor} Statistics</div>", unsafe_allow_html=True)
                            
                            stat_cols = st.columns(4)
                            with stat_cols[0]:
                                st.metric(
                                    label="Average", 
                                    value=f"{sensor_subset['data'].mean():.1f}"
                                )
                            
                            with stat_cols[1]:
                                st.metric(
                                    label="Maximum", 
                                    value=f"{sensor_subset['data'].max():.1f}"
                                )
                            
                            with stat_cols[2]:
                                st.metric(
                                    label="Minimum", 
                                    value=f"{sensor_subset['data'].min():.1f}"
                                )
                            
                            with stat_cols[3]:
                                st.metric(
                                    label="Data Points", 
                                    value=f"{sensor_subset.shape[0]}"
                                )
                    else:
                        # Original statistics display
                        stat_cols = st.columns(4)
                        with stat_cols[0]:
                            st.metric(
                                label="Average", 
                                value=f"{filtered_df['data'].mean():.1f}"
                            )
                        
                        with stat_cols[1]:
                            st.metric(
                                label="Maximum", 
                                value=f"{filtered_df['data'].max():.1f}"
                            )
                        
                        with stat_cols[2]:
                            st.metric(
                                label="Minimum", 
                                value=f"{filtered_df['data'].min():.1f}"
                            )
                        
                        with stat_cols[3]:
                            st.metric(
                                label="Data Points", 
                                value=f"{filtered_df.shape[0]}"
                            )
                
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("No sensor data available for this workout.")
        else:
            st.info("Selected workout not found. Please choose another workout.")

    # Share achievement section with improved UI
    st.markdown("<div class='share-container'>", unsafe_allow_html=True)
    
    st.markdown("<div class='share-header'>Share Your Achievement</div>", unsafe_allow_html=True)
    st.markdown("<div class='share-description'>Let your friends know about your progress and inspire them!</div>", unsafe_allow_html=True)
    
    # Display current steps more prominently
    st.markdown(f"<div class='metric-value' style='margin-bottom: 25px;'>{total_steps:,} steps</div>", unsafe_allow_html=True)
    
    # Use a more appealing button
    if st.button("📣 Share My Achievement", key="share_steps"):
        # Use the correct user_id here - don't hardcode
        content = f"Look at this! I walked {total_steps} steps today!"
        success = insert_post_into_posts_table(user_id, content)
        
        if success:
            st.markdown("<div style='color: #4CAF50; margin-top: 15px; font-weight: 600;'>🎉 Your achievement has been shared with the community!</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)