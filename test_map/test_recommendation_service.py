import sys
import os
import unittest
from unittest.mock import patch, MagicMock, Mock
import json
import requests

# Add the parent directory to the path so we can import from map_feature
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Now import the module under test
from map_feature.recommendation_service import TrailRecommendationService

class TestTrailRecommendationService(unittest.TestCase):
    
    def setUp(self):
        # Set up common test variables
        self.project_id = "test-project"
        self.location = "us-central1"  # Use a valid supported region
        # Mock environment variable
        with patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY": "test-api-key"}):
            self.service = TrailRecommendationService(self.project_id, self.location)
        
        # Common test data
        self.current_trail = {
            "name": "Lands End Coastal Trail",
            "difficulty": "Moderate",
            "length_km": "5.0 km",
            "elevation": "150 m"
        }
        self.user_input = "I want a moderate coastal trail with good views"
    
    # Tests for __init__ method
    @patch('map_feature.recommendation_service.vertexai.init')
    @patch('map_feature.recommendation_service.vertexai.generative_models.GenerativeModel')
    def test_init_success(self, mock_model, mock_init):
        # Ensure the mock returns something usable
        mock_model.return_value = MagicMock()
        
        # Test that initialization works correctly with API key
        with patch.dict(os.environ, {"GOOGLE_MAPS_API_KEY": "test-api-key"}):
            service = TrailRecommendationService("test-project", "us-central1")
            
        # Verify that VertexAI was initialized correctly
        mock_init.assert_called_once_with(project="test-project", location="us-central1")
    
    @patch('vertexai.init')
    @patch('vertexai.generative_models.GenerativeModel')
    @patch('builtins.print')
    def test_init_without_api_key(self, mock_print, mock_model, mock_init):
        # Test initialization without an API key
        with patch.dict(os.environ, {}, clear=True):
            with patch('streamlit.secrets.get', return_value=None):
                service = TrailRecommendationService("test-project", "test-location")
        
        # Verify warning message is printed
        mock_print.assert_called_with("Warning: Google Maps API key not found")
        self.assertIsNone(service.api_key)
        

    # Tests for _init_vertex_ai method
    @patch('map_feature.recommendation_service.vertexai.init')
    @patch('map_feature.recommendation_service.vertexai.generative_models.GenerativeModel')
    def test_init_vertex_ai_success(self, mock_model, mock_init):
        # Ensure the mock returns something usable
        mock_model.return_value = MagicMock()
        
        # Use a valid region that's in the supported regions list
        self.service.location = "us-central1"
        
        # Test successful initialization of VertexAI
        self.service._init_vertex_ai()
        
        # Verify that VertexAI was initialized correctly
        mock_init.assert_called_with(project=self.project_id, location="us-central1")

    
    @patch('vertexai.init', side_effect=Exception("VertexAI initialization error"))
    @patch('builtins.print')
    def test_init_vertex_ai_failure(self, mock_print, mock_init):
        # Test handling of VertexAI initialization failure
        self.service._init_vertex_ai()
        
        # Verify error handling
        mock_print.assert_called_with("Error initializing VertexAI: VertexAI initialization error")
        self.assertIsNone(self.service.model)
    
    # Tests for get_trail_recommendation method
    @patch.object(TrailRecommendationService, '_search_google_places')
    @patch.object(TrailRecommendationService, '_parse_json_from_response')
    def test_get_trail_recommendation_success(self, mock_parse_json, mock_search_places):
        # Mock VertexAI model response
        mock_model_response = MagicMock()
        mock_model_response.text = '{"trail_type": "coastal hike", "search_terms": "scenic coastal trail", "example_name": "Pacific View Trail"}'
        self.service.model = MagicMock()
        self.service.model.generate_content.return_value = mock_model_response
        
        # Mock parsed JSON result
        mock_parse_json.return_value = {
            "trail_type": "coastal hike",
            "search_terms": "scenic coastal trail",
            "example_name": "Pacific View Trail"
        }
        
        # Mock Google Places API response
        mock_search_places.return_value = {
            "place_id": "place123",
            "name": "Pacific View Trail",
            "vicinity": "San Francisco",
            "rating": 4.7
        }
        
        # Call the method
        result = self.service.get_trail_recommendation(self.user_input, self.current_trail)
        
        # Verify results
        self.assertEqual(result["name"], "Pacific View Trail")
        self.assertEqual(result["vicinity"], "San Francisco")
        self.assertEqual(result["rating"], 4.7)
        self.assertTrue(result["external"])
    
    @patch.object(TrailRecommendationService, '_get_fallback_recommendation')
    def test_get_trail_recommendation_failure(self, mock_fallback):
        # Test when model is not available
        self.service.model = None
        mock_fallback.return_value = {"name": "Fallback Trail"}
        
        # Call the method
        result = self.service.get_trail_recommendation(self.user_input, self.current_trail)
        
        # Verify fallback was called
        mock_fallback.assert_called_once()
        self.assertEqual(result["name"], "Fallback Trail")
    
    # Tests for _parse_json_from_response method
    def test_parse_json_from_response_success(self):
        # Test successful JSON parsing
        response_text = '{"trail_type": "coastal hike", "search_terms": "scenic trail", "example_name": "Test Trail"}'
        result = self.service._parse_json_from_response(response_text)
        
        # Verify parsed JSON
        self.assertEqual(result["trail_type"], "coastal hike")
        self.assertEqual(result["search_terms"], "scenic trail")
        self.assertEqual(result["example_name"], "Test Trail")
    
    def test_parse_json_from_response_failure(self):
        # Test handling of invalid JSON
        invalid_text = "This is not a valid JSON response"
        result = self.service._parse_json_from_response(invalid_text)
        
        # Verify empty dictionary is returned
        self.assertEqual(result, {})
    
    # Tests for _search_google_places method
    @patch('requests.get')
    def test_search_google_places_success(self, mock_get):
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "status": "OK",
            "results": [
                {
                    "place_id": "place123",
                    "name": "Test Trail",
                    "vicinity": "Test Location",
                    "rating": 4.5
                }
            ]
        }
        mock_get.return_value = mock_response
        
        # Call method
        result = self.service._search_google_places("hiking trail", "San Francisco")
        
        # Verify results
        self.assertEqual(result["place_id"], "place123")
        self.assertEqual(result["name"], "Test Trail")
        
        # Verify API call parameters
        mock_get.assert_called_once()
        call_args = mock_get.call_args[1]
        self.assertEqual(call_args["params"]["query"], "hiking trail near San Francisco")
        self.assertEqual(call_args["params"]["key"], "test-api-key")
    
    def test_search_google_places_no_api_key(self):
        # Test when API key is not available
        self.service.api_key = None
        result = self.service._search_google_places("hiking trail", "San Francisco")
        
        # Verify empty dict is returned
        self.assertEqual(result, {})
    
    # Tests for _create_ai_suggested_trail_fallback method
    def test_create_ai_suggested_trail_fallback_success(self):
        # Mock AI recommendation
        recommendation = {
            "trail_type": "forest trail",
            "example_name": "Redwood Path"
        }
        
        # Mock model response
        mock_response = MagicMock()
        mock_response.text = "This trail offers beautiful forest views. Perfect for nature lovers."
        self.service.model = MagicMock()
        self.service.model.generate_content.return_value = mock_response
        
        # Call method
        result = self.service._create_ai_suggested_trail_fallback(recommendation, "I want a forest trail")
        
        # Verify results
        self.assertEqual(result["name"], "Redwood Path")
        self.assertEqual(result["explanation"], "This trail offers beautiful forest views. Perfect for nature lovers.")
        self.assertTrue(result["suggested"])
        self.assertTrue(result["external"])
    
    def test_create_ai_suggested_trail_fallback_model_error(self):
        # Test handling of model error
        recommendation = {
            "trail_type": "forest trail",
            "example_name": "Redwood Path"
        }
        
        # Mock model error
        self.service.model = MagicMock()
        self.service.model.generate_content.side_effect = Exception("Model error")
        
        # Call method
        result = self.service._create_ai_suggested_trail_fallback(recommendation, "I want a forest trail")
        
        # Verify fallback explanation is used
        self.assertEqual(result["name"], "Redwood Path")
        self.assertIn("offers exactly what you're looking for", result["explanation"])
        self.assertTrue(result["suggested"])
        
    # Tests for _estimate_difficulty method
    def test_estimate_difficulty_easy(self):
        # Test easy difficulty detection
        difficulty = self.service._estimate_difficulty("I want an easy beginner-friendly trail")
        self.assertEqual(difficulty, "Easy")
        
    # Tests for _select_emoji method
    def test_select_emoji_matching(self):
        # Test emoji selection based on keywords
        emoji = self.service._select_emoji("I want a trail near a lake", {})
        self.assertEqual(emoji, "🏞️")
        
        emoji = self.service._select_emoji("A forested trail", {})
        self.assertEqual(emoji, "🌲")
        
        emoji = self.service._select_emoji("mountain view", {})
        self.assertEqual(emoji, "⛰️")
    
    def test_select_emoji_default(self):
        # Test default emoji
        emoji = self.service._select_emoji("a regular trail", {})
        self.assertEqual(emoji, "🥾")
    
    # Tests for _get_fallback_recommendation method
    def test_get_fallback_recommendation(self):
        # Test fallback recommendation
        result = self.service._get_fallback_recommendation()
        
        # Verify fallback properties
        self.assertEqual(result["name"], "Panoramic Trail")
        self.assertEqual(result["difficulty"], "Moderate")
        self.assertEqual(result["emoji"], "🥾")
        self.assertTrue(result["fallback"])
        self.assertTrue(result["external"])

if __name__ == '__main__':
    unittest.main()