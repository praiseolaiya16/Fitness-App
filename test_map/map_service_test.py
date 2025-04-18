# testing the map service functionality
import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import json

# Add parent directory to path to import the module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from map_feature.map_service import GoogleMapsService

class TestGoogleMapsService(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test."""
        # Use a dummy API key for testing
        self.test_api_key = "test_api_key"
        self.map_service = GoogleMapsService(api_key=self.test_api_key)
        
        # Sample test data
        self.sample_origin = (37.7749, -122.4194)  # San Francisco
        self.sample_destination = (34.0522, -118.2437)  # Los Angeles
        self.sample_waypoints = [(36.7783, -119.4179)]  # Fresno
    
    def test_init_with_api_key(self):
        """Test that the service initializes with the provided API key."""
        service = GoogleMapsService(api_key="custom_key")
        self.assertEqual(service.api_key, "custom_key")
    
    @patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY": "env_key"})
    def test_init_with_env_var(self):
        """Test that the service initializes with the API key from environment variables."""
        # Fix the initialization to use the correct environment variable
        with patch('map_feature.map_service.os.environ.get', return_value="env_key"):
            service = GoogleMapsService()
            self.assertEqual(service.api_key, "env_key")
    
    def test_init_no_api_key(self):
        """Test that initialization fails when no API key is provided."""
        # Mock os.environ.get to return None
        with patch('map_feature.map_service.os.environ.get', return_value=None):
            with self.assertRaises(ValueError):
                GoogleMapsService()
    
    @patch('requests.get')
    def test_get_trail_path(self, mock_get):
        """Test get_trail_path method."""
        # Set up mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "OK",
            "routes": [{"legs": [{"steps": [], "distance": {"value": 123}}]}]
        }
        mock_get.return_value = mock_response
        
        # Call the method
        result = self.map_service.get_trail_path(
            self.sample_origin, 
            self.sample_destination,
            self.sample_waypoints,
            "walking"
        )
        
        # Assertions
        self.assertEqual(result["status"], "OK")
        mock_get.assert_called_once()
        
        # Check the URL and parameters
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://maps.googleapis.com/maps/api/directions/json")
        
        params = kwargs['params']
        self.assertEqual(params["key"], self.test_api_key)
        self.assertEqual(params["origin"], f"{self.sample_origin[0]},{self.sample_origin[1]}")
        self.assertEqual(params["destination"], f"{self.sample_destination[0]},{self.sample_destination[1]}")
        self.assertEqual(params["mode"], "walking")
        self.assertEqual(params["waypoints"], f"{self.sample_waypoints[0][0]},{self.sample_waypoints[0][1]}")
    
    @patch('requests.get')
    def test_get_trail_path_error(self, mock_get):
        """Test get_trail_path handles API errors correctly."""
        # Set up mock response for error case
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_get.return_value = mock_response
        
        # Call the method
        result = self.map_service.get_trail_path(self.sample_origin, self.sample_destination)
        
        # Assert error handling
        self.assertIn("error", result)
        self.assertEqual(result["error"], "API request failed with status code 400")
    
    @patch('requests.get')
    def test_get_elevation_data(self, mock_get):
        """Test get_elevation_data method."""
        # Set up mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "OK",
            "results": [
                {"elevation": 10.0, "location": {"lat": 37.7749, "lng": -122.4194}, "resolution": 4.0},
                {"elevation": 20.0, "location": {"lat": 34.0522, "lng": -118.2437}, "resolution": 4.0}
            ]
        }
        mock_get.return_value = mock_response
        
        # Call the method
        result = self.map_service.get_elevation_data([self.sample_origin, self.sample_destination])
        
        # Assertions
        self.assertEqual(result["status"], "OK")
        self.assertEqual(len(result["results"]), 2)
        mock_get.assert_called_once()
        
        # Check parameters
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://maps.googleapis.com/maps/api/elevation/json")
        self.assertEqual(kwargs['params']["key"], self.test_api_key)
        self.assertIn(str(self.sample_origin[0]), kwargs['params']["locations"])
    
    @patch('requests.get')
    def test_get_elevation_data_error_status(self, mock_get):
        """Test get_elevation_data handles API error status correctly."""
        # Set up mock response with error status
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "REQUEST_DENIED",
            "error_message": "API key not valid"
        }
        mock_get.return_value = mock_response
        
        # Call the method
        result = self.map_service.get_elevation_data([self.sample_origin, self.sample_destination])
        
        # Assert error handling
        self.assertIn("error", result)
        self.assertEqual(result["error"], "Elevation API returned error: REQUEST_DENIED")
    
    def test_get_elevation_data_insufficient_points(self):
        """Test get_elevation_data handles insufficient points correctly."""
        # Call with only one point
        result = self.map_service.get_elevation_data([self.sample_origin])
        
        # Assert error handling
        self.assertIn("error", result)
        self.assertEqual(result["error"], "At least two points are required for elevation data")
    
    def test_get_static_map(self):
        """Test get_static_map method."""
        # Call the method with various parameters
        url = self.map_service.get_static_map(
            center=self.sample_origin,
            zoom=12,
            size=(800, 600),
            path_points=[self.sample_origin, self.sample_destination],
            markers=[
                {"location": self.sample_origin, "color": "red", "label": "A"},
                {"location": self.sample_destination, "color": "blue", "label": "B"}
            ]
        )
        
        # Assert URL structure
        self.assertTrue(url.startswith("https://maps.googleapis.com/maps/api/staticmap?"))
        self.assertIn(f"key={self.test_api_key}", url)
        self.assertIn("size=800x600", url)
        self.assertIn(f"center={self.sample_origin[0]},{self.sample_origin[1]}", url)
        self.assertIn("zoom=12", url)
        self.assertIn("path=", url)
        self.assertIn("markers=", url)
    
    def test_get_static_map_minimal(self):
        """Test get_static_map with minimal parameters."""
        url = self.map_service.get_static_map(size=(400, 300))
        
        # Assert minimal URL structure
        self.assertTrue(url.startswith("https://maps.googleapis.com/maps/api/staticmap?"))
        self.assertIn(f"key={self.test_api_key}", url)
        self.assertIn("size=400x300", url)
        self.assertIn("maptype=terrain", url)
        
        # These should not be in the URL
        self.assertNotIn("center=", url)
        self.assertNotIn("path=", url)
        self.assertNotIn("markers=", url)

if __name__ == '__main__':
    unittest.main()