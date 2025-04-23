import os
import requests
import json
import math
import polyline
from typing import Dict, List, Tuple, Any
from google.cloud import bigquery

class TrailService:
    def __init__(self, db_client=None):
        self.db_client = db_client or bigquery.Client()
    
    def get_trails(self, filters=None):
        """
        Fetch trails from BigQuery with optional filters.
        
        Args:
            filters: Optional dictionary of filter conditions
            
        Returns:
            List of trail dictionaries
        """
        query = """
        SELECT 
            trail_id, name, difficulty, emoji, 
            length_km, elevation, 
            start_latitude, start_longitude,
            end_latitude, end_longitude,
            coordinates, creation_date
        FROM `section-a6-dream-team.ISE.Trail`
        """
        
        where_clauses = []
        if filters:
            if 'difficulty' in filters:
                where_clauses.append(f"difficulty = '{filters['difficulty']}'")
            if 'min_length' in filters:
                where_clauses.append(f"CAST(REPLACE(length_km, ' km', '') AS FLOAT64) >= {filters['min_length']}")
            if 'max_length' in filters:
                where_clauses.append(f"CAST(REPLACE(length_km, ' km', '') AS FLOAT64) <= {filters['max_length']}")
        
        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)
        
        query_job = self.db_client.query(query)
        results = query_job.result()
        
        trails = []
        for row in results:
            coords_list = self._parse_coordinates(row.coordinates)
            
            trail = {
                'trail_id': row.trail_id,
                'name': row.name,
                'difficulty': row.difficulty,
                'emoji': row.emoji,
                'length_km': row.length_km,
                'elevation': row.elevation,
                'start_latitude': float(row.start_latitude),
                'start_longitude': float(row.start_longitude),
                'end_latitude': float(row.end_latitude),
                'end_longitude': float(row.end_longitude),
                'coordinates': coords_list,
                'creation_date': row.creation_date
            }
            trails.append(trail)
        
        return trails
    
    def _parse_coordinates(self, coordinates_str):
        """
        Parse coordinates string into a list of (lat, lng) tuples.
        
        Args:
            coordinates_str: String representation of coordinates from BigQuery
            
        Returns:
            List of (latitude, longitude) tuples
        """
        if not coordinates_str:
            return []
            
        coords_str = coordinates_str.strip('[]')
        
        try:
            coords_list = [float(x.strip()) for x in coords_str.split(',')]
            
            coordinates = []
            for i in range(0, len(coords_list), 2):
                if i + 1 < len(coords_list):
                    coordinates.append((coords_list[i], coords_list[i+1]))
            
            return coordinates
        except (ValueError, AttributeError) as e:
            print(f"Error parsing coordinates: {e}")
            # Return at least start and end coordinates based on the row data
            return []


class GoogleMapsService:
        def __init__(self, api_key: str = None):
            """Initialize the Google Maps service with API key."""
            import streamlit as st

            self.api_key = api_key
            
            if not self.api_key and hasattr(st, 'secrets') and 'GOOGLE_MAPS_API_KEY' in st.secrets:
                self.api_key = st.secrets["GOOGLE_MAPS_API_KEY"]["api_key"]
            
            # fallback to env variable
            if not self.api_key:
                self.api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
                
            if not self.api_key:
                raise ValueError("Google Maps API key is required")
        
        def get_static_map(self, center: Tuple[float, float] = None, 
                      zoom: int = 13, size: Tuple[int, int] = (600, 400),
                      path_points: List[Tuple[float, float]] = None,
                      markers: List[Dict[str, Any]] = None,
                      path_encoded: str = None) -> str:
            """
            Generate a static map URL using the Maps Static API.
            
            Args:
                center: (latitude, longitude) center point
                zoom: Zoom level (0-21)
                size: (width, height) in pixels
                path_points: List of (latitude, longitude) points to draw a path
                markers: List of marker dictionaries with 'location', 'color', 'label'
                path_encoded: Encoded polyline path (alternative to path_points)
                
            Returns:
                URL string for the static map image
            """
            base_url = "https://maps.googleapis.com/maps/api/staticmap"
            
            params = {
                "key": self.api_key,
                "size": f"{size[0]}x{size[1]}",
                "scale": 2,  # retina display support
                "maptype": "terrain" 
            }
        
            if center:
                params["center"] = f"{center[0]},{center[1]}"
                if zoom is not None:
                    params["zoom"] = zoom
            
            if path_encoded:
                # Use encoded polyline for efficiency (better for long paths)
                params["path"] = f"color:0x0000ff|weight:3|enc:{path_encoded}"
            elif path_points and len(path_points) > 1:
                path_str = "color:0x0000ff|weight:3"
                for lat, lng in path_points:
                    path_str += f"|{lat},{lng}"
                params["path"] = path_str
            
            if markers:
                marker_params = []
                for marker in markers:
                    marker_str = ""
                    if "color" in marker:
                        marker_str += f"color:{marker['color']}|"
                    if "label" in marker:
                        marker_str += f"label:{marker['label']}|"
                    if "location" in marker:
                        lat, lng = marker["location"]
                        marker_str += f"{lat},{lng}"
                    marker_params.append(marker_str)
                
                if marker_params:
                    params["markers"] = "|".join(marker_params)
            
            # build URL
            url = base_url + "?" + "&".join([f"{k}={v}" for k, v in params.items()])
            return url
        
        def generate_trail_map(self, trail_data, include_route=True):
            """
            Generate a static map for a trail using trail data from BigQuery.
            
            Args:
                trail_data: Trail dictionary from TrailService
                include_route: Whether to fetch the actual route using the Directions API
                
            Returns:
                URL string for the static map image
            """
            # coordinates based on trail data
            start_point = (trail_data['start_latitude'], trail_data['start_longitude'])
            end_point = (trail_data['end_latitude'], trail_data['end_longitude'])
            
            # markers for start and end point
            markers = [
                {
                    'location': start_point,
                    'color': 'green',
                    'label': 'S'  # Start
                },
                {
                    'location': end_point,
                    'color': 'red',
                    'label': 'E'  # End
                }
            ]
            
            # zoom based on trail length
            try:
                trail_length = float(trail_data['length_km'].replace(' km', '').strip())
                zoom = 14  # default
                if trail_length > 8:
                    zoom = 12
                elif trail_length > 5:
                    zoom = 13
            except (ValueError, AttributeError):
                zoom = 13 
            
            # coordinates from trail data
            if 'coordinates' in trail_data and trail_data['coordinates']:
                path_points = trail_data['coordinates']
            else:
                # line for start and end
                path_points = [start_point, end_point]
            
            # center point
            center_lat = (start_point[0] + end_point[0]) / 2
            center_lng = (start_point[1] + end_point[1]) / 2
            
            return self.get_static_map(
                center=(center_lat, center_lng),
                zoom=zoom,
                size=(800, 600),
                path_points=path_points,
                markers=markers
            )
