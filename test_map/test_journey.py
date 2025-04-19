import unittest
from unittest.mock import patch, MagicMock, Mock
import os
import sys
import json
from map_feature.trail_service import TrailService, GoogleMapsService

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class TestJourneyFeature(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test."""
        # sample trail for testing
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
                'coordinates': [(37.7757, -122.4243), (37.789, -122.4079)],
                'creation_date': '2025-04-01'
            }
        ]
        
        os.environ["GOOGLE_MAPS_API_KEY"] = "test_api_key"
    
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
        

        mock_st.secrets = {'google_maps_api_key': 'test_secret_key'}
        

        from map_feature.journey_feature import journey_feature
        

        journey_feature()
        

        mock_bigquery_client.assert_called_once()
        mock_trail_service.assert_called_once_with(mock_bigquery_client.return_value)
        mock_google_maps_service.assert_called_once()
        

        mock_trail_service_instance.get_trails.assert_called_once()
        
        mock_st.title.assert_called_with("Super chill trail, just for you")


if __name__ == '__main__':
    unittest.main()