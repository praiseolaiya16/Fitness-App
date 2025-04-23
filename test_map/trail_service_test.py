import unittest
from unittest.mock import patch, MagicMock, Mock
import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from map_feature.trail_service import TrailService, GoogleMapsService

class TestTrailService(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test."""
        self.mock_db_client = MagicMock()
        self.trail_service = TrailService(db_client=self.mock_db_client)
        
        self.sample_row = MagicMock()
        self.sample_row.trail_id = 'trail_1'
        self.sample_row.name = 'Southern California Trail'
        self.sample_row.difficulty = 'Easy'
        self.sample_row.emoji = '🌱'
        self.sample_row.length_km = '3.3 km'
        self.sample_row.elevation = '2 m'
        self.sample_row.start_latitude = '34.0555'
        self.sample_row.start_longitude = '-118.2435'
        self.sample_row.end_latitude = '34.0655'
        self.sample_row.end_longitude = '-118.2535'
        self.sample_row.coordinates = '[34.0555, -118.2435, 34.0655, -118.2535]'
        self.sample_row.creation_date = '2025-04-01'
    
    def test_init(self):
        """Test TrailService initializes with the provided client."""
        self.assertEqual(self.trail_service.db_client, self.mock_db_client)
    
    def test_get_trails_no_filters(self):
        """Test get_trails method with no filters."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [self.sample_row]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trails = self.trail_service.get_trails()
        
        self.mock_db_client.query.assert_called_once()
        query_arg = self.mock_db_client.query.call_args[0][0]
        self.assertIn("SELECT", query_arg)
        self.assertIn("FROM `section-a6-dream-team.ISE.Trail`", query_arg)
        self.assertNotIn("WHERE", query_arg)
        
        self.assertEqual(len(trails), 1)
        trail = trails[0]
        self.assertEqual(trail['trail_id'], 'trail_1')
        self.assertEqual(trail['name'], 'Southern California Trail')
        self.assertEqual(trail['difficulty'], 'Easy')
        self.assertEqual(trail['length_km'], '3.3 km')
        
        self.assertEqual(len(trail['coordinates']), 2)
        self.assertEqual(trail['coordinates'][0], (34.0555, -118.2435))
        self.assertEqual(trail['coordinates'][1], (34.0655, -118.2535))
    
    def test_get_trails_with_filters(self):
        """Test get_trails method with filters."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [self.sample_row]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        filters = {
            'difficulty': 'Easy',
            'min_length': 2.0,
            'max_length': 5.0
        }
        trails = self.trail_service.get_trails(filters)
        
        self.mock_db_client.query.assert_called_once()
        query_arg = self.mock_db_client.query.call_args[0][0]
        self.assertIn("WHERE", query_arg)
        self.assertIn("difficulty = 'Easy'", query_arg)
        self.assertIn("CAST(REPLACE(length_km, ' km', '') AS FLOAT64) >= 2.0", query_arg)
        self.assertIn("CAST(REPLACE(length_km, ' km', '') AS FLOAT64) <= 5.0", query_arg)
        
        self.assertEqual(len(trails), 1)
    
    def test_parse_coordinates_empty(self):
        """Test _parse_coordinates method with empty coordinates."""
        # empty brackets
        empty_coords = '[]'
        result = self.trail_service._parse_coordinates(empty_coords)
        self.assertEqual(result, [])
        
        # None
        result = self.trail_service._parse_coordinates(None)
        self.assertEqual(result, [])
        
        # empty string
        result = self.trail_service._parse_coordinates('')
        self.assertEqual(result, [])
    
    def test_parse_coordinates_single_pair(self):
        """Test _parse_coordinates method with a single coordinate pair."""
        single_coords = '[34.0555, -118.2435]'
        result = self.trail_service._parse_coordinates(single_coords)
        self.assertEqual(result, [(34.0555, -118.2435)])
    
    def test_parse_coordinates_multiple_pairs(self):
        """Test _parse_coordinates method with multiple coordinate pairs."""
        multi_coords = '[34.0555, -118.2435, 34.0655, -118.2535, 34.0755, -118.2635]'
        result = self.trail_service._parse_coordinates(multi_coords)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0], (34.0555, -118.2435))
        self.assertEqual(result[1], (34.0655, -118.2535))
        self.assertEqual(result[2], (34.0755, -118.2635))
    
    @patch('map_feature.trail_service.print')
    def test_parse_coordinates_invalid(self, mock_print):
        """Test _parse_coordinates method with invalid coordinates."""
        # non-numeric values -- should create err.
        invalid_coords = '[abc, def]'
        result = self.trail_service._parse_coordinates(invalid_coords)
        self.assertEqual(result, [])
        mock_print.assert_called()
        
        # Odd number of coordinates
        odd_coords = '[34.0555, -118.2435, 34.0655]'
        result = self.trail_service._parse_coordinates(odd_coords)
        self.assertEqual(result, [(34.0555, -118.2435)])  # only include complete pairs
    
    def test_get_trails_empty_results(self):
        """Test get_trails method when no trails are found."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = []  # empty result set
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trails = self.trail_service.get_trails()
        
        self.mock_db_client.query.assert_called_once()
        self.assertEqual(len(trails), 0)  # return an empty list
    
    def test_get_trails_multiple_results(self):
        """Test get_trails method with multiple trails returned."""
        sample_row_1 = MagicMock()
        sample_row_1.trail_id = 'trail_1'
        sample_row_1.name = 'Southern California Trail'
        sample_row_1.difficulty = 'Easy'
        sample_row_1.emoji = '🌱'
        sample_row_1.length_km = '3.3 km'
        sample_row_1.elevation = '2 m'
        sample_row_1.start_latitude = '34.0555'
        sample_row_1.start_longitude = '-118.2435'
        sample_row_1.end_latitude = '34.0655'
        sample_row_1.end_longitude = '-118.2535'
        sample_row_1.coordinates = '[34.0555, -118.2435, 34.0655, -118.2535]'
        sample_row_1.creation_date = '2025-04-01'
        
        sample_row_2 = MagicMock()
        sample_row_2.trail_id = 'trail_2'
        sample_row_2.name = 'Mountain Trail'
        sample_row_2.difficulty = 'Hard'
        sample_row_2.emoji = '🏔️'
        sample_row_2.length_km = '8.5 km'
        sample_row_2.elevation = '350 m'
        sample_row_2.start_latitude = '37.7749'
        sample_row_2.start_longitude = '-122.4194'
        sample_row_2.end_latitude = '37.7850'
        sample_row_2.end_longitude = '-122.4000'
        sample_row_2.coordinates = '[37.7749, -122.4194, 37.7850, -122.4000]'
        sample_row_2.creation_date = '2025-04-05'
        
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [sample_row_1, sample_row_2]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trails = self.trail_service.get_trails()
        
        self.mock_db_client.query.assert_called_once()
        self.assertEqual(len(trails), 2)
        
        # verify trail 1
        self.assertEqual(trails[0]['trail_id'], 'trail_1')
        self.assertEqual(trails[0]['name'], 'Southern California Trail')
        self.assertEqual(trails[0]['difficulty'], 'Easy')
        
        # verify trail 2
        self.assertEqual(trails[1]['trail_id'], 'trail_2')
        self.assertEqual(trails[1]['name'], 'Mountain Trail')
        self.assertEqual(trails[1]['difficulty'], 'Hard')


class TestGoogleMapsService(unittest.TestCase):
      def setUp(self):
        """Set up test fixtures before each test."""
        self.api_key = "test_api_key"
        # Mock the streamlit secrets and os.environ to ensure tests work
        with patch('streamlit.secrets', {"GOOGLE_MAPS_API_KEY": {"api_key": self.api_key}}), \
             patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY": self.api_key}):
            self.maps_service = GoogleMapsService()
        
        self.sample_trail = {
            'trail_id': 'trail_1',
            'name': 'Southern California Trail',
            'difficulty': 'Easy',
            'emoji': '🌱',
            'length_km': '3.3 km',
            'elevation': '2 m',
            'start_latitude': 34.0555,
            'start_longitude': -118.2435,
            'end_latitude': 34.0655,
            'end_longitude': -118.2535,
            'coordinates': [(34.0555, -118.2435), (34.0600, -118.2500), (34.0655, -118.2535)],
            'creation_date': '2025-04-01'
        }
    
        def test_init_with_api_key(self):
            """Test GoogleMapsService initializes with the provided API key."""
            # Mock streamlit secrets to ensure it works
            with patch('streamlit.secrets', {"GOOGLE_MAPS_API_KEY": {"api_key": self.api_key}}):
                maps_service = GoogleMapsService()
                self.assertEqual(maps_service.api_key, self.api_key)
        
        @patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY": "env_api_key"})
        def test_init_with_env_api_key(self):
            """Test GoogleMapsService initializes with API key from environment."""
            # Mock streamlit to return no secrets so it falls back to environment
            with patch('streamlit.secrets', {}):
                maps_service = GoogleMapsService()
                self.assertEqual(maps_service.api_key, "env_api_key")
        
        def test_init_without_api_key(self):
            """Test GoogleMapsService raises error when no API key is provided."""
            # Clear both streamlit secrets and env variables
            with patch('streamlit.secrets', {}), \
                patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ValueError):
                    GoogleMapsService()
    
        def test_get_static_map_basic(self):
            """Test get_static_map method with basic parameters."""
            center = (34.0555, -118.2435)
            zoom = 14
            size = (600, 400)
            
            url = self.maps_service.get_static_map(center=center, zoom=zoom, size=size)
            
            # check that the URL has required parameters
            self.assertIn("maps.googleapis.com/maps/api/staticmap", url)
            self.assertIn(f"key={self.api_key}", url)
            self.assertIn("size=600x400", url)
            self.assertIn("center=34.0555,-118.2435", url)
            self.assertIn("zoom=14", url)
        
        def test_get_static_map_with_path(self):
            """Test get_static_map method with a path of points."""
            path_points = [
                (34.0555, -118.2435),
                (34.0600, -118.2500),
                (34.0655, -118.2535)
            ]
            
            url = self.maps_service.get_static_map(path_points=path_points)
            
            # check URL has path parameters
            path_param = "path=color:0x0000ff|weight:3"
            for lat, lng in path_points:
                path_param += f"|{lat},{lng}"
                
            self.assertIn(path_param.replace(" ", ""), url.replace(" ", ""))
        
        def test_get_static_map_with_markers(self):
            """Test get_static_map method with markers."""
            markers = [
                {
                    'location': (34.0555, -118.2435),
                    'color': 'green',
                    'label': 'S'
                },
                {
                    'location': (34.0655, -118.2535),
                    'color': 'red',
                    'label': 'E'
                }
            ]
            
            url = self.maps_service.get_static_map(markers=markers)
            
            # check URL has marker parameters
            self.assertIn("markers=", url)
            self.assertIn("color:green|label:S|34.0555,-118.2435", url.replace(" ", ""))
            self.assertIn("color:red|label:E|34.0655,-118.2535", url.replace(" ", ""))
        
        def test_get_static_map_with_path_encoded(self):
            """Test get_static_map method with encoded path."""
            path_encoded = "a~l~Fjk~uOwHJy@P" 
            
            url = self.maps_service.get_static_map(path_encoded=path_encoded)
            
            # check URL has encoded path parameter
            self.assertIn(f"path=color:0x0000ff|weight:3|enc:{path_encoded}", url)
        
        def test_generate_trail_map(self):
            """Test generate_trail_map method."""
            url = self.maps_service.generate_trail_map(self.sample_trail)
            
            # check URL has the expected parameters
            self.assertIn("maps.googleapis.com/maps/api/staticmap", url)
            self.assertIn(f"key={self.api_key}", url)
            self.assertIn("size=800x600", url)
            
            # check for center calculation
            center_lat = (self.sample_trail['start_latitude'] + self.sample_trail['end_latitude']) / 2
            center_lng = (self.sample_trail['start_longitude'] + self.sample_trail['end_longitude']) / 2
            center_param = f"center={center_lat},{center_lng}"
            self.assertIn(center_param.replace(" ", ""), url.replace(" ", ""))
            
            # check for markers
            self.assertIn("markers=", url)
            self.assertIn("color:green|label:S|34.0555,-118.2435", url.replace(" ", ""))
            self.assertIn("color:red|label:E|34.0655,-118.2535", url.replace(" ", ""))
            
            # check for path
            path_param = "path=color:0x0000ff|weight:3"
            for lat, lng in self.sample_trail['coordinates']:
                path_param += f"|{lat},{lng}"
            self.assertIn(path_param.replace(" ", ""), url.replace(" ", ""))
        
        def test_generate_trail_map_zoom_adjustment(self):
            """Test that generate_trail_map adjusts zoom based on trail length."""
            short_trail = dict(self.sample_trail)  
            short_trail['length_km'] = '2.5 km'
            
            short_url = self.maps_service.generate_trail_map(short_trail)
            self.assertIn("zoom=14", short_url)  # default zoom for short trails

            medium_trail = dict(self.sample_trail)
            medium_trail['length_km'] = '6.0 km'
            
            medium_url = self.maps_service.generate_trail_map(medium_trail)
            self.assertIn("zoom=13", medium_url)  # medium zoom for medium trails

            long_trail = dict(self.sample_trail)
            long_trail['length_km'] = '10.0 km'
            
            long_url = self.maps_service.generate_trail_map(long_trail)
            self.assertIn("zoom=12", long_url)  # low zoom for long trails
        
        def test_generate_trail_map_no_coordinates(self):
            """Test generate_trail_map method when no coordinates are provided."""
            trail_no_coords = dict(self.sample_trail)
            trail_no_coords['coordinates'] = []
            
            url = self.maps_service.generate_trail_map(trail_no_coords)
            
            # start and end points in the path
            self.assertIn("path=", url)
            path_param = f"path=color:0x0000ff|weight:3|{trail_no_coords['start_latitude']},{trail_no_coords['start_longitude']}|{trail_no_coords['end_latitude']},{trail_no_coords['end_longitude']}"
            self.assertIn(path_param.replace(" ", ""), url.replace(" ", ""))
        
        def test_generate_trail_map_invalid_length(self):
            """Test generate_trail_map method with invalid length format."""
            trail_invalid_length = dict(self.sample_trail)
            trail_invalid_length['length_km'] = 'unknown'
            
            url = self.maps_service.generate_trail_map(trail_invalid_length)
            
            # default zoom
            self.assertIn("zoom=13", url)


if __name__ == '__main__':
    unittest.main()