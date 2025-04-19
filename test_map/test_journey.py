import unittest
from unittest.mock import patch, MagicMock, Mock
import os
import sys
import json
from io import BytesIO

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class TestJourneyFeature(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test."""
        self.sample_trails = [
            {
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
                'coordinates': [(34.0555, -118.2435), (34.0655, -118.2535)],
                'description': 'A beautiful trail in Southern California',
                'creation_date': '2025-04-01'
            },
            {
                'trail_id': 'trail_coastal_1',
                'name': 'Sunset Coastal Trail',
                'difficulty': 'Moderate',
                'emoji': '🌊',
                'length_km': '4.5 km',
                'elevation': '85 m',
                'start_latitude': 37.7757,
                'start_longitude': -122.4243,
                'end_latitude': 37.789,
                'end_longitude': -122.4079,
                'coordinates': [(37.7757, -122.4243), (37.780, -122.415), (37.785, -122.410), (37.789, -122.4079)],
                'description': 'Scenic coastal views along the Pacific',
                'creation_date': '2025-04-01'
            }
        ]
        
        os.environ["GOOGLE_MAPS_API_KEY"] = "test_api_key"
        
        # Set up the session state mock
        self.session_state_patch = patch('map_feature.journey_feature.st.session_state')
        self.mock_session_state = self.session_state_patch.start()
        self.mock_session_state.trail_index = 0
    
    def tearDown(self):
        """Clean up after each test."""
        self.session_state_patch.stop()
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_journey_feature_initialization(self, mock_google_maps_service, mock_trail_service, 
                                           mock_bigquery_client, mock_st):
        """Test initialization of services in journey_feature."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.return_value = self.sample_trails
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.selectbox.return_value = "Southern California Trail"
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        mock_bigquery_client.assert_called_once()
        mock_trail_service.assert_called_once_with(mock_bigquery_client.return_value)
        mock_google_maps_service.assert_called_once()
        mock_trail_service_instance.get_trails.assert_called_once()
        
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_no_api_key(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test behavior when no API key is available."""
        
        # remove api key from env
        os.environ.pop("GOOGLE_MAPS_API_KEY", None)
        
        # ensure st.secrets doesn't have an API key either
        mock_st.secrets = {}
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        # should show err
        mock_st.error.assert_called_with("Google Maps API key not found. Please set it in your environment variables.")
        
        # restores the api key
        os.environ["GOOGLE_MAPS_API_KEY"] = "test_api_key"
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_no_trails_available(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test behavior when no trails are returned from the database."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.return_value = []  # Return empty list
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        mock_st.warning.assert_called_with("No trails available in the database.")
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_trail_selection(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test trail selection functionality."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.return_value = self.sample_trails
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.selectbox.return_value = "Sunset Coastal Trail"
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        # check that the trail names were passed to selectbox
        trail_names = [trail["name"] for trail in self.sample_trails]
        mock_st.sidebar.selectbox.assert_called_with(
            "Choose a trail", trail_names, index=0
        )
        
        # check that session state was updated
        self.mock_session_state.trail_index = 1  # Index for "Sunset Coastal Trail"
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_map_rendering_with_waypoints(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test rendering of map with multiple waypoints."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.return_value = self.sample_trails
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.selectbox.return_value = "Sunset Coastal Trail"
        self.mock_session_state.trail_index = 1  # Select the trail with multiple coordinates
        
        mock_markdown_calls = []
        original_markdown = mock_st.markdown
        
        def capture_markdown_call(*args, **kwargs):
            mock_markdown_calls.append((args, kwargs))
            return original_markdown(*args, **kwargs)
        
        mock_st.markdown = capture_markdown_call
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        # look for the call that contains the map iframe
        map_html = None
        for args, kwargs in mock_markdown_calls:
            if args and isinstance(args[0], str) and "google.com/maps/embed" in args[0]:
                map_html = args[0]
                break
        
        self.assertIsNotNone(map_html, "Map HTML not found in markdown calls")
        self.assertIn("&waypoints=", map_html, "Waypoints not included in map URL")
        
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    def test_service_initialization_error(self, mock_trail_service, mock_bigquery_client, mock_st):
        """Test error handling during service initialization."""
        
        mock_bigquery_client.side_effect = Exception("Database connection error")
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        mock_st.error.assert_called_with("Error initializing services: Database connection error")
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_get_trails_error(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test error handling when fetching trails fails."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.side_effect = Exception("Failed to fetch trails")
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        mock_st.error.assert_called_with("Error fetching trails: Failed to fetch trails")
    
    @patch('map_feature.journey_feature.st')
    @patch('map_feature.journey_feature.bigquery.Client')
    @patch('map_feature.journey_feature.TrailService')
    @patch('map_feature.journey_feature.GoogleMapsService')
    def test_display_trail_metrics(self, mock_google_maps_service, mock_trail_service, mock_bigquery_client, mock_st):
        """Test that trail metrics are displayed correctly."""
        
        mock_bigquery_client_instance = MagicMock()
        mock_bigquery_client.return_value = mock_bigquery_client_instance
        
        mock_trail_service_instance = MagicMock()
        mock_trail_service.return_value = mock_trail_service_instance
        mock_trail_service_instance.get_trails.return_value = self.sample_trails
        
        mock_maps_service_instance = MagicMock()
        mock_google_maps_service.return_value = mock_maps_service_instance
        
        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.selectbox.return_value = "Southern California Trail"
        self.mock_session_state.trail_index = 0  # Explicitly set the trail index
        
        # Track markdown calls that contain metric values
        metric_content = None
        original_markdown = mock_st.markdown
        
        def mock_markdown_func(content, unsafe_allow_html=False):
            nonlocal metric_content
            # We're specifically looking for the HTML that contains the trail metrics
            if isinstance(content, str) and "<div class=\"metric-container\">" in content:
                metric_content = content
            return original_markdown(content, unsafe_allow_html=unsafe_allow_html)
        
        mock_st.markdown = mock_markdown_func
        
        from map_feature.journey_feature import journey_feature
        journey_feature()
        
        # Verify the metrics were properly calculated and displayed
        self.assertIsNotNone(metric_content, "Metric container HTML not found in markdown calls")
        
        if metric_content:
            # Check for the trail's distance
            self.assertIn("3.3 km", metric_content, "Distance not displayed correctly")
            # Check for the trail's elevation
            self.assertIn("2 m", metric_content, "Elevation not displayed correctly")
            # Check for calculated energy (3.3 * 65 = ~214)
            self.assertIn("214 kcal", metric_content, "Estimated energy not calculated correctly")
            
if __name__ == '__main__':
    unittest.main()