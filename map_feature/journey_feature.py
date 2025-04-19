import streamlit as st
import os
from PIL import Image
import requests
from io import BytesIO
from google.cloud import bigquery
from map_feature.trail_service import TrailService, GoogleMapsService

def journey_feature():
    """
    Display the trail map feature with data from BigQuery.
    """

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
    
    
    st.title("Super chill trail, just for you")
    st.caption("Trail type: Forest Walk")
    
    # Trail selection in sidebar
    st.sidebar.header("Which trail would you like?")
    selected_trail_id = st.sidebar.selectbox(
        "Choose a trail",
        options=[t["trail_id"] for t in trails],
        format_func=lambda x: next((t["name"] for t in trails if t["trail_id"] == x), x)
    )
    
    # Get selected trail
    selected_trail = next((t for t in trails if t["trail_id"] == selected_trail_id), None)
    
    if selected_trail:
        # Display the trail map
        try:
            map_url = maps_service.generate_trail_map(selected_trail, include_route=True)
            response = requests.get(map_url)
            if response.status_code == 200:
                img = Image.open(BytesIO(response.content))
                st.image(img, use_container_width=True)
            else:
                st.error(f"Error loading map: Status code {response.status_code}")
        except Exception as e:
            st.error(f"Error generating map: {str(e)}")
        
        # Display trail metrics in a horizontal layout
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("**Pace**")
            st.markdown("00:24:43")
        
        with col2:
            st.markdown("**Distance**")
            st.markdown(f"{selected_trail['length_km']}")
        
        with col3:
            st.markdown("**Elevation**")
            st.markdown(f"{selected_trail['elevation']}")
        
        with col4:
            st.markdown("**Energy**")
            st.markdown("245 kcal")
        
        # Trail action button
        st.button("Start", type="primary", use_container_width=True)
    else:
        st.info("Please select a trail from the sidebar to view details.")

if __name__ == "__main__":
    journey_feature()