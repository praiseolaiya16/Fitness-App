import streamlit as st
import os
import math
from PIL import Image
import requests
from io import BytesIO
from google.cloud import bigquery
from map_feature.trail_service import TrailService, GoogleMapsService
from map_feature.recommendation_service import TrailRecommendationService # Import the new recommendation service

def journey_feature():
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
        margin: 0 auto 20px auto; 
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        height: 80vh; 
        width: 90%; 
        max-width: 1200px; 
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
    .block-container {
        max-width: 1400px; 
        padding-left: 2rem;
        padding-right: 2rem;
        margin: 0 auto;
    }
    .recommendation-box {
        background-color: white;
        border-radius: 8px;
        padding: 15px;
        margin-top: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .recommendation-title {
        font-weight: bold;
        color: #333;
        margin-bottom: 10px;
        font-size: 18px;
    }
    iframe {
        width: 100% !important;
    }
    </style>
    """, unsafe_allow_html=True)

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
        
        # Initialize the recommendation service
        try:
            recommendation_service = TrailRecommendationService()
        except Exception as e:
            st.error(f"Error initializing recommendation service: {str(e)}")
            recommendation_service = None
            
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
    
    # URL parameter handling for direct trail links
    query_params = st.query_params
    if "trail" in query_params:
        trail_id = query_params["trail"][0]
        for i, trail in enumerate(trails):
            if str(trail["trail_id"]) == trail_id:
                st.session_state.trail_index = i
                break

    trail_names = [trail["name"] for trail in trails]
    selected_trail_name = st.sidebar.selectbox(
        "Choose a trail", trail_names, index=st.session_state.trail_index
    )
    st.session_state.trail_index = trail_names.index(selected_trail_name)
    selected_trail = trails[st.session_state.trail_index]

    st.markdown(f"<h1 style='text-align: center; color: #333;'>{selected_trail['name']}</h1>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="trail-info">
        <div class="trail-emoji">{selected_trail['emoji']}</div>
        <div class="trail-difficulty">{selected_trail['difficulty']}</div>
    </div>
    """, unsafe_allow_html=True)

    if 'description' in selected_trail:
        st.markdown(f"""
        <div class="description-box">
            <p>{selected_trail['description']}</p>
        </div>
        """, unsafe_allow_html=True)

    if selected_trail:
        start_lat = selected_trail['start_latitude']
        start_lng = selected_trail['start_longitude']
        end_lat = selected_trail['end_latitude']
        end_lng = selected_trail['end_longitude']

        trail_coordinates = selected_trail.get('coordinates', [(start_lat, start_lng), (end_lat, end_lng)])

        waypoints = ""
        if len(trail_coordinates) > 2:
            waypoint_coords = trail_coordinates[1:-1]
            if waypoint_coords:
                formatted_waypoints = []
                waypoint_step = max(1, len(waypoint_coords) // 8)
                for i in range(0, len(waypoint_coords), waypoint_step):
                    lat, lng = waypoint_coords[i]
                    formatted_waypoints.append(f"{lat},{lng}")

                if formatted_waypoints:
                    waypoints = "&waypoints=" + "|".join(formatted_waypoints)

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
        
        # Add the recommendation section
        st.markdown("""
        <div style="margin-top: 30px; margin-bottom: 10px">
            <h1 style="color: #000000;">Excited for another trail?</h1>
            <p style="color: #000000;">Tell us what you're looking for and we'll give you our best recommendation!</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Add the text input for user preferences
        user_input = st.text_input("", key="trail_recommendation_input", 
                                  placeholder="e.g., I want a challenging trail with water views", max_chars=80)
        
        # Add a button to trigger the recommendation
        if st.button("Get Recommendation", key="recommend_button"):
            if user_input and recommendation_service:
                with st.spinner("Finding the perfect trail for you..."):
                    try:
                        # Get recommendation directly from VertexAI with Google Places API
                        recommended_trail = recommendation_service.get_trail_recommendation(
                            user_input=user_input,
                            current_trail=selected_trail,  # This should contain all trail data including coordinates
                            available_trails=trails
                        )
                        
                        if recommended_trail:
                            # Create a clean Google Maps search URL
                            trail_name = recommended_trail['name'].replace(' ', '+')
                            place_id = recommended_trail.get('place_id', '')
                            
                            # Create the Google Maps URL - if we have a place_id use it, otherwise just search by name
                            if place_id:
                                maps_url = f"https://www.google.com/maps/search/?api=1&query={trail_name}&query_place_id={place_id}"
                            else:
                                maps_url = f"https://www.google.com/maps/search/?api=1&query={trail_name}"
                            
                            # Display the recommendation with its AI-generated explanation
                            st.markdown(f"""
                            <div class="info-box" style="margin-top: 20px; color: #000000;">
                                <h4 style="color: #000000;">Recommended Trail:</h4>
                                <div class="trail-info">
                                    <div class="trail-emoji">{recommended_trail['emoji']}</div>
                                    <div style="color: #000000; font-size: 22px;"><strong>{recommended_trail['name']}</strong> - {recommended_trail['difficulty']}</div>
                                </div>
                                <div style="margin-top: 10px; color: #000000;">
                                    <p style="color: #000000; font-style: italic; font-size: 18px;">{recommended_trail.get('explanation', '')}</p>
                                </div>
                                <div style="margin-top: 10px; color: #000000; font-size: 16px;">
                                    <a href="{maps_url}" target="_blank" style="color: #0066cc;">View on Google Maps</a>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.info("Sorry, I couldn't find a matching trail. Try describing what you're looking for differently.")
                    except Exception as e:
                        st.error(f"Error generating recommendation: {str(e)}")
            elif not user_input:
                st.warning("Please enter a description of what kind of trail you're looking for.")

if __name__ == "__main__":
    journey_feature()