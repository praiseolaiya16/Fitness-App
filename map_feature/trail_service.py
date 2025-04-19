import os
import requests
import json
from typing import Dict, List, Tuple, Any
from google.cloud import bigquery
import polyline

class TrailService:
    def __init__(self, db_client=None):
        """Initialize the Trail service with BigQuery client."""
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
        
        # Add filters if provided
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
            # Parse coordinates string to get all waypoints
            coords_str = row.coordinates.strip('[]')
            coords_list = [float(x.strip()) for x in coords_str.split(',')]
            
            # Format coordinates as (lat, lng) pairs
            coordinates = []
            for i in range(0, len(coords_list), 2):
                if i + 1 < len(coords_list):
                    coordinates.append((coords_list[i], coords_list[i+1]))
            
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
                'coordinates': coordinates,
                'creation_date': row.creation_date
            }
            trails.append(trail)
        
        return trails
    
    def get_trail_by_id(self, trail_id):
        """
        Fetch a specific trail by ID.
        
        Args:
            trail_id: ID of the trail to fetch
            
        Returns:
            trail dictionary or None if not found
        """
        query = f"""
        SELECT 
            trail_id, name, difficulty, emoji, 
            length_km, elevation, 
            start_latitude, start_longitude,
            end_latitude, end_longitude,
            coordinates, creation_date
        FROM `section-a6-dream-team.ISE.Trail`
        WHERE trail_id = '{trail_id}'
        """
        
        query_job = self.db_client.query(query)
        results = query_job.result()
        
        for row in results:
            # Parse coordinates string to get all waypoints
            coords_str = row.coordinates.strip('[]')
            coords_list = [float(x.strip()) for x in coords_str.split(',')]
            
            # Format coordinates as (lat, lng) pairs
            coordinates = []
            for i in range(0, len(coords_list), 2):
                if i + 1 < len(coords_list):
                    coordinates.append((coords_list[i], coords_list[i+1]))
            
            return {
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
                'coordinates': coordinates,
                'creation_date': row.creation_date
            }
        
        return None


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
            # Format waypoints as Google Maps expects: "via:lat,lng|via:lat,lng"
            waypoints_str = "|".join([f"via:{lat},{lng}" for lat, lng in waypoints])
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
        
        # The API accepts at most 512 locations per request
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
            "scale": 2,  # Retina display support
            "maptype": "terrain" 
        }
        
        # Add center and zoom if provided
        if center:
            params["center"] = f"{center[0]},{center[1]}"
            params["zoom"] = zoom
        
        # Add path if provided
        if path_encoded:
            # Use encoded polyline for efficiency (better for long paths)
            params["path"] = f"color:0x0000ff|weight:3|enc:{path_encoded}"
        elif path_points and len(path_points) > 1:
            # Use explicit path points
            path_str = "color:0x0000ff|weight:3"
            for lat, lng in path_points:
                path_str += f"|{lat},{lng}"
            params["path"] = path_str
        
        # Add markers if provided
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
        
        # Build URL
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
        # Extract coordinates from trail data
        start_point = (trail_data['start_latitude'], trail_data['start_longitude'])
        end_point = (trail_data['end_latitude'], trail_data['end_longitude'])
        
        # Create markers for start and end points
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
        
        # Create path points
        if include_route:
            # Use Directions API to get the actual route
            route_data = self.get_trail_path(start_point, end_point, mode="walking")
            
            if "routes" in route_data and len(route_data["routes"]) > 0:
                # Extract the path from the first route
                route = route_data["routes"][0]
                
                if "overview_polyline" in route and "points" in route["overview_polyline"]:
                    # Use the encoded polyline from the API
                    encoded_path = route["overview_polyline"]["points"]
                    return self.get_static_map(
                        center=None,  # Auto-center based on path
                        zoom=None,    # Auto-zoom based on path
                        size=(800, 600),
                        path_encoded=encoded_path,
                        markers=markers
                    )
                
                # Fall back to extracting individual points if necessary
                path_points = []
                if "legs" in route and len(route["legs"]) > 0:
                    for leg in route["legs"]:
                        if "steps" in leg:
                            for step in leg["steps"]:
                                if "start_location" in step:
                                    lat = step["start_location"]["lat"]
                                    lng = step["start_location"]["lng"]
                                    path_points.append((lat, lng))
                                if "end_location" in step:
                                    lat = step["end_location"]["lat"]
                                    lng = step["end_location"]["lng"]
                                    path_points.append((lat, lng))
                
                if path_points:
                    # Calculate appropriate zoom and center
                    center_lat = (start_point[0] + end_point[0]) / 2
                    center_lng = (start_point[1] + end_point[1]) / 2
                    
                    # Estimate zoom based on trail length
                    trail_length = float(trail_data['length_km'].replace(' km', '').strip())
                    zoom = 14  # Default
                    if trail_length > 8:
                        zoom = 12
                    elif trail_length > 5:
                        zoom = 13
                    
                    return self.get_static_map(
                        center=(center_lat, center_lng),
                        zoom=zoom,
                        size=(800, 600),
                        path_points=path_points,
                        markers=markers
                    )
        
        # If we can't get a route or don't want to, use a simple path between start and end
        # Use coordinates from the trail data if available
        if 'coordinates' in trail_data and trail_data['coordinates']:
            path_points = trail_data['coordinates']
        else:
            # Create a simple line between start and end
            path_points = [start_point, end_point]
        
        # Calculate center point and zoom
        center_lat = (start_point[0] + end_point[0]) / 2
        center_lng = (start_point[1] + end_point[1]) / 2
        
        # Estimate zoom based on trail length
        trail_length = float(trail_data['length_km'].replace(' km', '').strip())
        zoom = 14  # Default
        if trail_length > 8:
            zoom = 12
        elif trail_length > 5:
            zoom = 13
        
        return self.get_static_map(
            center=(center_lat, center_lng),
            zoom=zoom,
            size=(800, 600),
            path_points=path_points,
            markers=markers
        )
        
    def get_trail_elevation_profile(self, trail_data):
        """
        Generate elevation profile for a trail.
        
        Args:
            trail_data: Dictionary with trail information
            
        Returns:
            Dictionary with elevation data and distances
        """
        # Use coordinates from the trail data if available
        if 'coordinates' in trail_data and len(trail_data['coordinates']) > 1:
            path_points = trail_data['coordinates']
        else:
            # Extract start and end points
            start_point = (trail_data['start_latitude'], trail_data['start_longitude'])
            end_point = (trail_data['end_latitude'], trail_data['end_longitude'])
            
            # Try to get the route from the Directions API
            route_data = self.get_trail_path(start_point, end_point, mode="walking")
            
            if "routes" in route_data and len(route_data["routes"]) > 0:
                # Extract the path from the first route
                route = route_data["routes"][0]
                
                if "overview_polyline" in route and "points" in route["overview_polyline"]:
                    # Decode the polyline to get the path
                    encoded_path = route["overview_polyline"]["points"]
                    decoded_path = polyline.decode(encoded_path)
                    # polyline gives (lat, lng) but we need to sample points
                    # Sample points along the path
                    num_samples = 20
                    path_points = []
                    for i in range(min(num_samples, len(decoded_path))):
                        idx = (i * len(decoded_path)) // num_samples
                        path_points.append(decoded_path[idx])
                else:
                    # Fall back to extracting individual points -- added by ClaudeAI
                    path_points = []
                    if "legs" in route and len(route["legs"]) > 0:
                        for leg in route["legs"]:
                            if "steps" in leg:
                                for step in leg["steps"]:
                                    if "start_location" in step:
                                        lat = step["start_location"]["lat"]
                                        lng = step["start_location"]["lng"]
                                        path_points.append((lat, lng))
                                    if "end_location" in step:
                                        lat = step["end_location"]["lat"]
                                        lng = step["end_location"]["lng"]
                                        path_points.append((lat, lng))
            else:
                
                path_points = [start_point]
                lat_diff = end_point[0] - start_point[0]
                lng_diff = end_point[1] - start_point[1]
                
                for i in range(1, 19):
                    factor = i / 20.0
                    lat = start_point[0] + (lat_diff * factor)
                    lng = start_point[1] + (lng_diff * factor)
                    path_points.append((lat, lng))
                
                path_points.append(end_point)
        
        
        elevation_data = self.get_elevation_data(path_points)
        
        if elevation_data.get("status") == "OK" and "results" in elevation_data:
            # calculate distance between points
            distances = [0]  
            total_distance = 0
            
            for i in range(1, len(path_points)):
                prev_point = path_points[i-1]
                curr_point = path_points[i]
                distance = self._calculate_distance(prev_point, curr_point)
                total_distance += distance
                distances.append(total_distance)
            
            
            result = {
                "status": "OK",
                "profile": []
            }
            
            for i, elev_point in enumerate(elevation_data["results"]):
                if i < len(distances):
                    result["profile"].append({
                        "distance": distances[i],
                        "elevation": elev_point["elevation"],
                        "latitude": path_points[i][0],
                        "longitude": path_points[i][1]
                    })
            
            return result
        
        return elevation_data
    
    def _calculate_distance(self, point1, point2):
        """
        Calculate the distance between two points using the Haversine formula.
        
        Args:
            point1: (latitude, longitude) tuple
            point2: (latitude, longitude) tuple
            
        Returns:
            Distance in kilometers
        """
        import math
        
        # earth rad in km
        R = 6371.0
        
        lat1, lon1 = point1
        lat2, lon2 = point2
        
        # coversion to rads
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Differences
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Haversine formula added by ClaudeAI
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        distance = R * c
        
        return distance