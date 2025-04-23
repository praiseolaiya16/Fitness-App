import vertexai
from vertexai.generative_models import GenerativeModel
from typing import List, Dict, Any, Optional
import os
import requests
import json
import streamlit as st

class TrailRecommendationService:
    """
    Service for generating personalized trail recommendations using VertexAI.
    """
    
    def __init__(self, project_id="section-a6-dream-team", location="us-central1"):
        """
        Initialize the recommendation service with VertexAI configuration.
        
        Args:
            project_id: The Google Cloud project ID
            location: The Google Cloud region for VertexAI
        """
        self.project_id = project_id
        self.location = location
        self.api_key = os.environ.get("GOOGLE_MAPS_API_KEY") or st.secrets.get("google_maps_api_key")
        if not self.api_key:
            print("Warning: Google Maps API key not found")
        self._init_vertex_ai()
        
    def _init_vertex_ai(self):
        """
        Initialize the VertexAI client.
        """
        try:
            vertexai.init(project=self.project_id, location=self.location)
            self.model = GenerativeModel("gemini-2.0-flash")
        except Exception as e:
            print(f"Error initializing VertexAI: {str(e)}")
            self.model = None
    
    def get_trail_recommendation(self, user_input: str, current_trail: Dict[str, Any],
                            available_trails: List[Dict[str, Any]] = None):
        """
        Generate a trail recommendation based on user input, using VertexAI to find an external trail.
        
        Args:
            user_input: The user's description of what kind of trail they're looking for
            current_trail: Dictionary containing information about the current trail
            available_trails: List of all available trails from the database (not used in this implementation)
            
        Returns:
            Dictionary with recommended trail information or None if no recommendation available
        """
        # Hardcoded dictionary mapping trail names to their cities
        trail_locations = {
            "Lands End Coastal Trail": "San Francisco",
            "Angels Landing Trail": "Zion",
            "Griffith Observatory Trail": "Los Angeles",
            "Central Park Lake Loop": "New York City",
            "Muir Woods Redwood Loop": "Mill Valley",
            "Highline Trail": "Siyeh Bend",
            "Golden Gate Promenade": "San Francisco"
        }
        
        if not self.model:
            return self._get_fallback_recommendation()
            
        try:
            # Get the current trail name
            trail_name = current_trail.get('name', '')
            
            # Look up the location in our hardcoded dictionary
            location = trail_locations.get(trail_name, "United States")
            
            # Step 1: Ask VertexAI to determine what kind of trail would be best
            trail_type_prompt = f"""
            You are an world-renowned hiking, outdoor, and climbing expert and enthusiast.
            The user is looking for a hiking trail and has described what they want as: "{user_input}"
            They are currently looking at a trail called "{current_trail['name']}" in {location}.
            If they ask for a trail nearby or do not specify where they want the trail to be, ENSURE the search terms include a location.
            If the input has nothing to do with outdoor activities, hiking, or climbing, do NOT HELP THEM. Give me some response to have them try again with a different prompt.

            Based on their description, determine:
            1. What specific type of trail would best match their preferences
            2. What search terms would be most effective to find this type of trail on Google Maps
            3. A 3-5 word trail name (descriptive but generic) that might match what they're looking for
            
            
            Format your response as a JSON object with these fields:
            {{"trail_type": "brief description of ideal trail type", 
            "search_terms": "specific search terms for Google Places API",
            "example_name": "example trail name"}}
            """
            
            #Capture reponse
            response = self.model.generate_content(trail_type_prompt)
            trail_recommendation = self._parse_json_from_response(response.text)
            
            if not trail_recommendation:
                return self._get_fallback_recommendation()
            
            # Step 2: Use the recommended search terms to query Google Places API
            search_terms = trail_recommendation.get("search_terms", f"hiking trail {user_input}")
            example_name = trail_recommendation.get("example_name", "Nature Trail")
            
            trail_result = self._search_google_places(search_terms, location)
            
            if not trail_result:
                # If no results, use the AI-suggested trail with fallback data
                return self._create_ai_suggested_trail_fallback(trail_recommendation, user_input)
            
            # Step 3: Ask VertexAI to explain why this trail is a good match
            explanation_prompt = f"""
            A user is looking for a hiking trail and described what they want as: "{user_input}"
            
            Based on their preferences, you've found a trail called "{trail_result['name']}" with the following details:
            - Location: {trail_result.get('vicinity', 'nearby')}
            - Rating: {trail_result.get('rating', 'Not rated')} stars
            
            Write exactly 3 sentences explaining why this trail is a good match for what they're looking for.
            Focus on connecting the trail's features to their specific preferences. Do not mention anything about the user under ANY circumstances.
            Be enthusiastic but realistic. Mention the ratings if the trail has a rating of atleast 4.5.

            """
            
            explanation_response = self.model.generate_content(explanation_prompt)
            explanation = explanation_response.text.strip()
            
            # Create the final recommendation object
            return {
                'trail_id': 'external-' + trail_result.get('place_id', '1'),
                'name': trail_result.get('name', example_name),
                'difficulty': self._estimate_difficulty(user_input),
                'emoji': self._select_emoji(user_input, trail_result),
                'vicinity': trail_result.get('vicinity', 'Nearby'),
                'rating': trail_result.get('rating', 'N/A'),
                'explanation': explanation,
                'external': True,
                'place_id': trail_result.get('place_id', '')
            }
            
        except Exception as e:
            print(f"Error generating external trail recommendation: {str(e)}")
            return self._get_fallback_recommendation()
    
    def _parse_json_from_response(self, text: str) -> Dict[str, Any]:
        """
        Extract JSON from model response.
        
        Args:
            text: Response text from VertexAI
            
        Returns:
            Parsed JSON or empty dict if parsing fails
        """
        import re
        import json
        
        # Try to find JSON pattern in the text
        json_pattern = r'(\{.*\})'
        json_match = re.search(json_pattern, text, re.DOTALL)
        
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except:
                pass
                
        # If regex approach fails, try a more lenient approach
        try:
            # Find opening and closing braces
            start = text.find('{')
            end = text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
        except:
            pass
            
        return {}
    
    def _search_google_places(self, search_terms: str, location: str) -> Dict[str, Any]:
        """
        Search for places using Google Places API.
        
        Args:
            search_terms: Search terms for the API
            location: Location to search near
            
        Returns:
            Dictionary with place details or empty dict if search fails
        """
        if not self.api_key:
            return {}
            
        try:
            # Build the Places API Text Search request
            base_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
            params = {
                "query": f"{search_terms} near {location}",
                "key": self.api_key,
                "type": "park"  # Parks tend to include hiking trails
            }
            
            # Make the API request
            response = requests.get(base_url, params=params)
            results = response.json()
            
            # Check if we have results
            if results.get("status") == "OK" and results.get("results"):
                # Return the first result
                return results["results"][0]
        except Exception as e:
            print(f"Error searching Google Places: {str(e)}")
            
        return {}
    
    def _create_ai_suggested_trail_fallback(self, recommendation: Dict[str, Any], user_input: str) -> Dict[str, Any]:
        """
        Create a trail suggestion based on AI recommendation when no Google Places results are found.
        
        Args:
            recommendation: AI recommendation dictionary
            user_input: Original user input
            
        Returns:
            Dictionary with trail information
        """
        trail_type = recommendation.get("trail_type", "hiking trail")
        example_name = recommendation.get("example_name", "Nature Trail")
        
        # Generate explanation using VertexAI
        explanation_prompt = f"""
        A user is looking for a hiking trail and described what they want as: "{user_input}"
        
        Based on their preferences, you've determined that a {trail_type} named "{example_name}" would be ideal.
        
        Write exactly 2 sentences explaining why this kind of trail would be perfect for what they're looking for.
        Focus on connecting the trail's features to their specific preferences.
        """
        
        try:
            explanation_response = self.model.generate_content(explanation_prompt)
            explanation = explanation_response.text.strip()
        except:
            explanation = f"This {trail_type.lower()} offers exactly what you're looking for. The terrain and features align perfectly with your preferences."
        
        return {
            'trail_id': 'external-suggested',
            'name': example_name,
            'difficulty': self._estimate_difficulty(user_input),
            'emoji': self._select_emoji(user_input, {}),
            'length_km': '3.5 km',
            'elevation': '120 m',
            'vicinity': 'Nearby',
            'explanation': explanation,
            'external': True,
            'suggested': True  # Flag to indicate this is an AI suggestion without Google Places data
        }
    

    def _estimate_difficulty(self, user_input: str) -> str:
        """
        Estimate difficulty based on user input.
        Args:
            user_input: User's preference description
            
        Returns:
            Difficulty level (Easy, Moderate, Hard)
        """
        user_input_lower = user_input.lower()
        
        if any(word in user_input_lower for word in ["easy", "beginner", "simple", "short"]):
            return "Easy"
        if any(word in user_input_lower for word in ["hard", "difficult", "challenging", "steep", "strenuous"]):
            return "Hard"
            
        return "Moderate"
    
    def _select_emoji(self, user_input: str, place_data: Dict[str, Any]) -> str:
        """
        Select an appropriate emoji based on trail characteristics.
        
        Args:
            user_input: User's preference description
            place_data: Place data from Google Places API

        Returns:
            Appropriate emoji character
        """
        user_lower = user_input.lower()
        place_name = place_data.get("name", "").lower() if place_data else ""
        
        # Nature features
        if any(term in user_lower or term in place_name for term in ["lake", "pond", "reservoir", "swim"]):
            return "🏞️"
        if any(term in user_lower or term in place_name for term in ["river", "creek", "stream", "waterfall", "water"]):
            return "💦"
        if any(term in user_lower or term in place_name for term in ["forest", "woods", "tree"]):
            return "🌲"
        if any(term in user_lower or term in place_name for term in ["beach", "shore", "coast","ocean"]):
            return "🏖️"
        if any(term in user_lower or term in place_name for term in ["mountain", "peak", "summit", "hill", "climb"]):
            return "⛰️"
        if any(term in user_lower or term in place_name for term in ["view", "vista", "overlook", "scenic"]):
            return "🔭"
        
        # Default
        return "🥾"
    
    def _get_fallback_recommendation(self) -> Dict[str, Any]:
        """
        Provide a fallback recommendation when all else fails.
        
        Returns:
            Dictionary with trail information
        """
        return {
            'trail_id': 'external-fallback',
            'name': 'Panoramic Trail',
            'difficulty': 'Moderate',
            'emoji': '🥾',
            'length_km': '3.5 km',
            'elevation': '120 m',
            'vicinity': 'Nearby',
            'explanation': "This versatile trail offers beautiful views and varied terrain to match what you're looking for. The moderate difficulty provides a satisfying experience for hikers of most skill levels.",
            'external': True,
            'fallback': True
        }