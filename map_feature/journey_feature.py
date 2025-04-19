import streamlit as st
import os
import math
from PIL import Image
import requests
from io import BytesIO
from google.cloud import bigquery
from map_feature.trail_service import TrailService, GoogleMapsService

def journey_feature():
    """
    Display the trail map feature with data from BigQuery.
    """
    # Custom CSS for the light blue theme with improved readability
    st.markdown("""
    <style>
    .stApp {
        background-color: #e6f2f7;
    }
    .stButton button {
        background-color: #ff5252;
        color: white;
        font-weight: bold;
        font-size: 18px;
    }
    .info-box {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .metric-container {
        display: flex;
        justify-content: space-between;
        margin-top: 20px;
    }
    .metric-box {
        background-color: white;
        border-radius: 8px;
        padding: 15px;
        width: 30%;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-title {
        font-weight: bold;
        color: #555;
        margin-bottom: 5px;
        font-size: 18px;
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #333;
    }
    .map-container {
        border-radius: 10px;
        overflow: hidden;
        margin-bottom: 20px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        height: 450px;
    }
    .description-box {
        background-color: white;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .trail-info {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
    }
    .trail-emoji {
        font-size: 24px;
        margin-right: 8px;
    }
    .trail-difficulty {
        font-size: 16px;
        color: #555;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    # Initialize session state for trail selection
    if 'trail_index' not in st.session_state:
        st.session_state.trail_index = 0
    
    try:
        api_key = os.environ.get("GOOGLE_MAPS_API_KEY") or st.secrets.get("google_maps_api_key")
        if not api_key:
            st.error("Google Maps API key not found. Please set it in your environment variables.")
            return
        
        db_client = bigquery.Client()
        trail_service = TrailService(db_client)
        maps_service = GoogleMapsService(api_key)
    except Exception as e:
        st.error(f"Error initializing services: {str(e)}")
        return
    
    try:
        trails = trail_service.get_trails()
        if not trails:
            st.warning("No trails available in the database.")
            return
    except Exception as e:
        st.error(f"Error fetching trails: {str(e)}")
        return
    
    # Allow user to select a trail
    trail_names = [trail["name"] for trail in trails]
    selected_trail_name = st.sidebar.selectbox(
        "Choose a trail", trail_names, index=st.session_state.trail_index
    )
    st.session_state.trail_index = trail_names.index(selected_trail_name)
    selected_trail = trails[st.session_state.trail_index]
    
    # Main content
    st.markdown(f"<h1 style='text-align: center; color: #333;'>{selected_trail['name']}</h1>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="trail-info">
        <div class="trail-emoji">{selected_trail['emoji']}</div>
        <div class="trail-difficulty">{selected_trail['difficulty']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Trail description
    if 'description' in selected_trail:
        st.markdown(f"""
        <div class="description-box">
            <p>{selected_trail['description']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Trail map
    if selected_trail:
        # Get trail details
        start_lat = selected_trail['start_latitude']
        start_lng = selected_trail['start_longitude']
        end_lat = selected_trail['end_latitude']
        end_lng = selected_trail['end_longitude']
        
        # Create an interactive map with the trail overlay
        trail_coordinates = selected_trail.get('coordinates', [(start_lat, start_lng), (end_lat, end_lng)])
        
        # First waypoint is the starting point
        waypoints = ""
        if len(trail_coordinates) > 2:
            # Add intermediate waypoints 
            waypoint_coords = trail_coordinates[1:-1]
            if waypoint_coords:
                formatted_waypoints = []
                # Limit to 8 waypoints to avoid URL length issues
                waypoint_step = max(1, len(waypoint_coords) // 8)
                for i in range(0, len(waypoint_coords), waypoint_step):
                    lat, lng = waypoint_coords[i]
                    formatted_waypoints.append(f"{lat},{lng}")
                
                if formatted_waypoints:
                    waypoints = "&waypoints=" + "|".join(formatted_waypoints)
        
        # Use Google Maps Directions embedded map
        map_html = f"""
        <div class="map-container">
            <iframe
                width="100%"
                height="100%"
                frameborder="0" style="border:0"
                src="https://www.google.com/maps/embed/v1/directions?key={api_key}&origin={start_lat},{start_lng}&destination={end_lat},{end_lng}&mode=walking{waypoints}"
                allowfullscreen>
            </iframe>
        </div>
        """
        st.markdown(map_html, unsafe_allow_html=True)
        
        # Static trail metrics display (no timer-related metrics)
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-box">
                <div class="metric-title">Distance</div>
                <div class="metric-value">{selected_trail['length_km']}</div>
            </div>
            <div class="metric-box">
                <div class="metric-title">Elevation</div>
                <div class="metric-value">{selected_trail['elevation']}</div>
            </div>
            <div class="metric-box">
                <div class="metric-title">Estimated Energy</div>
                <div class="metric-value">{int(float(selected_trail['length_km'].replace(' km', '').strip()) * 65)} kcal</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    journey_feature()