import os
import requests
import json
from typing import Dict, List, Tuple, Any

class GoogleMapsService:
    def __init__(self, api_key: str = None):
        """Initialize the Google Maps service with API key."""
        self.api_key = api_key or os.environ.get("GOOGLE_MAPS_API_KEY")
        if not self.api_key:
            raise ValueError("Google Maps API key is required")
    
    def get_trail_path(self, origin: Tuple[float, float], destination: Tuple[float, float], 
                      waypoints: List[Tuple[float, float]] = None, 
                      mode: str = "walking") -> Dict[str, Any]:
        """
        Get a trail path between points using the Directions API.
        
        Args:
            origin: (latitude, longitude) of starting point
            destination: (latitude, longitude) of ending point
            waypoints: Optional list of (latitude, longitude) points to include in the route
            mode: Travel mode (walking, bicycling, driving)
            
        Returns:
            dictionary containing route information
        """
        base_url = "https://maps.googleapis.com/maps/api/directions/json"
        
        
        origin_str = f"{origin[0]},{origin[1]}"
        dest_str = f"{destination[0]},{destination[1]}"
        
        params = {
            "origin": origin_str,
            "destination": dest_str,
            "key": self.api_key,
            "mode": mode
        }
        
        
        if waypoints and len(waypoints) > 0:
            waypoints_str = "|".join([f"{lat},{lng}" for lat, lng in waypoints])
            params["waypoints"] = waypoints_str
        
        response = requests.get(base_url, params=params)
        if response.status_code != 200:
            return {"error": f"API request failed with status code {response.status_code}"}
        
        return response.json()
    
    def get_elevation_data(self, path_points: List[Tuple[float, float]]) -> Dict[str, Any]:
        """
        Get elevation data for points using the Elevation API.
        
        Args:
            path_points: List of (latitude, longitude) points
            
        Returns:
            Dictionary containing elevation data
        """
        base_url = "https://maps.googleapis.com/maps/api/elevation/json"
        
        
        if len(path_points) <= 1:
            return {"error": "At least two points are required for elevation data"}
        
        # The API accepts at most 512 locations per request if there is more, we need to batch the requests
        max_points = 500  # setting slightly below limit for safety
        all_results = []
        
        for i in range(0, len(path_points), max_points):
            batch = path_points[i:i + max_points]
            
            # Format the locations as a pipe-separated string
            locations = "|".join([f"{lat},{lng}" for lat, lng in batch])
            
            params = {
                "locations": locations,
                "key": self.api_key
            }
            
            response = requests.get(base_url, params=params)
            if response.status_code != 200:
                return {"error": f"Elevation API request failed with status code {response.status_code}"}
            
            data = response.json()
            if data.get("status") != "OK":
                return {"error": f"Elevation API returned error: {data.get('status')}"}
            
            all_results.extend(data.get("results", []))
        
        return {"results": all_results, "status": "OK"}
    
    def get_static_map(self, center: Tuple[float, float] = None, 
                       zoom: int = 13, size: Tuple[int, int] = (600, 400),
                       path_points: List[Tuple[float, float]] = None,
                       markers: List[Dict[str, Any]] = None) -> str:
        """
        Generate a static map URL using the Maps Static API.
        
        Args:
            center: (latitude, longitude) center point
            zoom: Zoom level (0-21)
            size: (width, height) in pixels
            path_points: List of (latitude, longitude) points to draw a path
            markers: List of marker dictionaries with 'location', 'color', 'label'
            
        Returns:
            URL string for the static map image
        """
        base_url = "https://maps.googleapis.com/maps/api/staticmap"
        
        params = {
            "key": self.api_key,
            "size": f"{size[0]}x{size[1]}",
            "scale": 2,  # Retina display support
            "maptype": "terrain" 
        }
        
        # add center and zoom
        if center:
            params["center"] = f"{center[0]},{center[1]}"
            params["zoom"] = zoom
        
        # if there is a path provided, add it 
        if path_points and len(path_points) > 1:
            path_str = "color:0x0000ff|weight:3"
            for lat, lng in path_points:
                path_str += f"|{lat},{lng}"
            params["path"] = path_str
        
        # markers if asked 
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
        
        # url
        url = base_url + "?" + "&".join([f"{k}={v}" for k, v in params.items()])
        return url