import unittest
from unittest.mock import patch, MagicMock
import streamlit as st
from community_page import display_community_page, get_friend_posts, genai_advice

class TestDisplayCommunityPage(unittest.TestCase):
    
    @patch('streamlit.session_state', new_callable=dict)
    @patch('community_page.genai_advice')
    @patch('community_page.get_friend_posts')
    @patch('streamlit.header')
    @patch('streamlit.subheader')
    @patch('streamlit.info')
    def test_session_state_initialization(self, mock_info, mock_subheader, mock_header, 
                                         mock_get_friend_posts, mock_genai_advice, mock_session_state):
        """Test that session state variables are properly initialized"""
        # Setup
        mock_genai_advice.return_value = "Test advice"
        mock_get_friend_posts.return_value = []
        user_id = "test_user"
        user_profile = {"full_name": "Test User"}
        workouts_list = []
        
        # Call the function
        display_community_page(user_id, user_profile, workouts_list)
        
        # Assertions
        self.assertIn("fitness_advice", mock_session_state)
        self.assertEqual(mock_session_state["fitness_advice"], "Test advice")
        self.assertIn("like_counts", mock_session_state)
        self.assertIn("liked_posts", mock_session_state)
        mock_genai_advice.assert_called_once_with(user_profile)
        mock_header.assert_called_once()
        mock_subheader.assert_called()
    
    @patch('streamlit.session_state', new_callable=dict)
    @patch('community_page.genai_advice')
    @patch('community_page.get_friend_posts')
    @patch('streamlit.container')
    @patch('streamlit.columns')
    @patch('streamlit.markdown')
    @patch('streamlit.button')
    def test_display_friend_posts_with_data(self, mock_button, mock_markdown, mock_columns, 
                                           mock_container, mock_get_friend_posts, 
                                           mock_genai_advice, mock_session_state):
        """Test displaying friend posts when posts exist"""
        # Setup
        mock_session_state.update({
            "fitness_advice": "Test advice",
            "like_counts": {},
            "liked_posts": {}
        })
        
        mock_container_instance = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_instance
        
        col1 = MagicMock()
        col2 = MagicMock()
        col3 = MagicMock()
        mock_columns.return_value = [col1, col2, col3]
        
        # Create test data for friend posts
        mock_get_friend_posts.return_value = [
            {
                "PostId": "post1",
                "AuthorId": "friend1",
                "Timestamp": "2025-04-01 12:00:00",
                "Content": "Test post content",
                "ImageUrl": "http://example.com/image.jpg",
                "Name": "Friend One",
                "UserImageUrl": "http://example.com/profile.jpg",
                "Username": "friend1"
            }
        ]
        
        # Call the function
        display_community_page("test_user", {"full_name": "Test User"}, [])
        
        # Assertions
        mock_get_friend_posts.assert_called_once_with("test_user")
        mock_container.assert_called()
        mock_columns.assert_called()
        self.assertIn("post1", mock_session_state["like_counts"])
        self.assertIn("post1", mock_session_state["liked_posts"])
        mock_button.assert_called()  # Verify like button was created
    
    @patch('streamlit.session_state', new_callable=dict)
    @patch('community_page.genai_advice')
    @patch('community_page.get_friend_posts')
    @patch('streamlit.info')
    def test_display_friend_posts_with_no_data(self, mock_info, mock_get_friend_posts, 
                                             mock_genai_advice, mock_session_state):
        """Test displaying friend posts when no posts exist"""
        # Setup
        mock_session_state.update({
            "fitness_advice": "Test advice",
            "like_counts": {},
            "liked_posts": {}
        })
        
        mock_get_friend_posts.return_value = []
        
        # Call the function
        display_community_page("test_user", {"full_name": "Test User"}, [])
        
        # Assertions
        mock_get_friend_posts.assert_called_once_with("test_user")
        # Check that info message about no posts is displayed
        mock_info.assert_any_call("No recent posts from your friends. Check back later!")
    
    def test_genai_advice_basic(self):
        """Test that genai_advice returns a motivational string"""
        #test that the function works and returns a string
        user_profile = {"full_name": "Test User"}
        
        # Call the function
        result = genai_advice(user_profile)
        
        # Just verify we got a non-empty string back
        self.assertTrue(isinstance(result, str))
        self.assertTrue(len(result) > 0)
        
        # This is a motivational fitness message, so it likely contains
        motivational_words = ['fitness', 'health', 'workout', 'exercise', 
                              'strong','motivation']
        
        # Check if at least one motivational word appears in the message
        contains_motivational_word = any(word.lower() in result.lower() for word in motivational_words)
        self.assertTrue(contains_motivational_word, 
                       f"Expected the advice to contain at least one motivational word, but got: {result}")

if __name__ == "__main__":
    unittest.main()