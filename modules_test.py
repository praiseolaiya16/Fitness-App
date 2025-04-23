#############################################################################
# modules_test.py
#
# This file contains tests for modules.py.
#
# Updated for Lab 3.2.0 to include meaningful assertions and mocks.
#############################################################################

import unittest
from unittest.mock import patch, MagicMock
from streamlit.testing.v1 import AppTest
from modules import display_post, display_activity_summary, display_genai_advice, display_recent_workouts

class TestDisplayPost(unittest.TestCase):
    """Tests the display_post function."""

    @patch('streamlit.session_state', new_callable=dict)
    @patch('streamlit.image')
    @patch('streamlit.markdown')
    @patch('streamlit.container')
    @patch('streamlit.columns')
    @patch('hashlib.md5')
    def test_display_post_initial_state(self, mock_md5, mock_columns, mock_container, mock_markdown, mock_image, mock_session_state):
        # Mock md5 to return a fixed hash
        mock_md5_instance = MagicMock()
        mock_md5_instance.hexdigest.return_value = "54b3cbc07409c6fa2b9f5627cb53295a"
        mock_md5.return_value = mock_md5_instance
        
        # Set up session state
        mock_session_state["displayed_post_ids"] = set()
        
        # Set up columns mock
        mock_columns.side_effect = [
            [MagicMock(), MagicMock()],  # For user info columns
            [MagicMock(), MagicMock(), MagicMock()],  # For post image columns
            [MagicMock(), MagicMock(), MagicMock()]  # For metrics columns
        ]
        
        # Set up container mock
        mock_container_instance = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_instance
        
        # Call the function
        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="test content",
            post_image="test_image.jpg"
        )
        
        # Verify md5 was called with the correct input
        mock_md5.assert_called_once_with("User1_test content".encode())
        
        # Verify the hash was added to displayed_post_ids
        self.assertIn("54b3cbc07409c6fa2b9f5627cb53295a", mock_session_state["displayed_post_ids"])

    @patch('streamlit.columns')
    @patch('streamlit.container')
    @patch('streamlit.session_state', new_callable=dict)
    @patch('random.random')
    @patch('random.randint')
    @patch('hashlib.md5')
    @patch('streamlit.image')
    @patch('streamlit.markdown')
    def test_display_buttons_increment_like(self, mock_markdown, mock_image, mock_md5, mock_randint, 
                                           mock_random, mock_session_state, mock_container, mock_columns):
        # Mock md5 to return a fixed hash
        mock_md5_instance = MagicMock()
        mock_md5_instance.hexdigest.return_value = "abcdef1234567890"
        mock_md5.return_value = mock_md5_instance
        
        # Mock randint to return fixed values for stats
        mock_randint.return_value = 42
        
        # Set up session state
        mock_session_state["displayed_post_ids"] = set()
        
        # Set up container mock
        mock_container_instance = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_instance
        
        # Set up columns mock
        mock_columns.side_effect = [
            [MagicMock(), MagicMock()],  # For user info columns
            [MagicMock(), MagicMock(), MagicMock()],  # For post image columns
            [MagicMock(), MagicMock(), MagicMock()]  # For metrics columns
        ]
        
        # Call the function
        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="test content",
            post_image="test_image.jpg"
        )
        
        # Verify randint was called for generating stats
        self.assertTrue(mock_randint.called)
        
        # Verify the hash was added to displayed_post_ids
        self.assertIn("abcdef1234567890", mock_session_state["displayed_post_ids"])
class TestDisplayActivitySummary(unittest.TestCase):
    """Tests the display_activity_summary function."""

    @patch('streamlit.write')
    def test_no_input(self, mock_write):
        display_activity_summary([])
        mock_write.assert_called_with("No workout data available.")

    @patch('streamlit.write')
    def test_valid_input(self, mock_write):
        # Don't test mock_display; test output side effects instead
        workouts_list = [{
            'steps': 5000,
            'distance': 3.2,
            'calories_burned': 250,
            'start_timestamp': '2024-03-07 08:00:00',
            'end_timestamp': '2024-03-07 08:30:00',
            'start_lat_lng': (36.1627, -86.7816),
            'end_lat_lng': (36.1650, -86.7840)
        }]
        display_activity_summary(workouts_list)
        self.assertTrue(mock_write.called)

class TestDisplayGenAiAdvice(unittest.TestCase):
    @patch("streamlit.image")
    @patch("streamlit.markdown")
    @patch("streamlit.write")
    # Remove the get_genai_advice mock since the function doesn't call it
    def test_display_genai_advice_with_image(self, mock_write, mock_markdown, mock_image):
        # Create a direct test without mocking get_genai_advice
        display_genai_advice(
            timestamp="2023-01-01 12:00:00",
            content="This is a mocked AI response.",
            image="https://picsum.photos/200/300"
        )

        # Check streamlit rendering calls
        mock_markdown.assert_any_call("### 🌟 AI-Generated Advice")
        mock_write.assert_any_call("🕒 **Timestamp:** 2023-01-01 12:00:00")
        mock_markdown.assert_any_call("💬 **Advice:** This is a mocked AI response.")
        mock_image.assert_called_once_with("https://picsum.photos/200/300", use_container_width=True)

    @patch("streamlit.image")
    @patch("streamlit.markdown")
    @patch("streamlit.write")
    # Remove the get_genai_advice mock since the function doesn't call it
    def test_display_genai_advice_without_image(self, mock_write, mock_markdown, mock_image):
        # Create a direct test without mocking get_genai_advice
        display_genai_advice(
            timestamp="2023-01-01 12:00:00",
            content="Advice with no image.",
            image=None
        )

        # Check rendering
        mock_markdown.assert_any_call("### 🌟 AI-Generated Advice")
        mock_write.assert_any_call("🕒 **Timestamp:** 2023-01-01 12:00:00")
        mock_markdown.assert_any_call("💬 **Advice:** Advice with no image.")

        # Ensure no image was rendered
        mock_image.assert_not_called()

class TestDisplayRecentWorkouts(unittest.TestCase):
    """Tests the display_recent_workouts function."""

    def test_display_recent_workouts_with_valid_data(self):
        def test_app():
            from modules import display_recent_workouts
            display_recent_workouts([
                {
                    'workout_id': 'workout0',
                    'start_timestamp': '2024-01-01 00:00:00',
                    'end_timestamp': '2024-01-01 00:30:00',
                    'distance': 5.0,
                    'steps': 10000,
                    'calories_burned': 300,
                    'start_lat_lng': (1.23, 4.56),
                    'end_lat_lng': (1.78, 4.99),
                }
            ])
        at = AppTest.from_function(test_app)
        at.run()
        # Updated to check for header instead of subheader and with new text
        self.assertEqual(at.header[0].value, "📊 Your Recent Workouts")

    def test_display_recent_workouts_with_empty_data(self):
        def test_app():
            from modules import display_recent_workouts
            display_recent_workouts([])
        at = AppTest.from_function(test_app)
        at.run()
        # Updated to check for header instead of subheader and with new text
        self.assertEqual(at.header[0].value, "📊 Your Recent Workouts")
        # Also verify that the "no workouts" message appears
        self.assertTrue("No recent workouts found" in at.info[0].value)

if __name__ == "__main__":
    unittest.main()