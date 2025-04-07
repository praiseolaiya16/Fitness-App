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
    def test_display_post_initial_state(self, mock_session_state):
        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="test content",
            post_image="test_image.jpg"
        )
        self.assertEqual(mock_session_state["content_User1_2023-01-01_12-00-00"], "test content")
        self.assertEqual(mock_session_state["post_image_User1_2023-01-01_12-00-00"], "test_image.jpg")
        self.assertEqual(mock_session_state["like_count_User1_2023-01-01_12-00-00"], 0)

    @patch('streamlit.columns')
    @patch('streamlit.container')
    @patch('streamlit.session_state', new_callable=dict)
    @patch('random.random')
    @patch('hashlib.md5')
    def test_display_buttons_increment_like(self, mock_md5, mock_random, mock_session_state, mock_container, mock_columns):
    # Mock random to return a fixed value
        mock_random.return_value = 0.123456
    
        # Mock md5 to return a fixed hash
        mock_md5_instance = MagicMock()
        mock_md5_instance.hexdigest.return_value = "abcdef1234567890"
        mock_md5.return_value = mock_md5_instance
        
        # Format the post_id like in the real function
        timestamp = "2023-01-01 12:00:00"
        username = "User1"
        post_id = f"{username}_{timestamp}".replace(" ", "_").replace(":", "-")
        
        # Update the mock with the correct post_id
        mock_session_state.update({
            f"content_{post_id}": "test content",
            f"post_image_{post_id}": "test_image.jpg",
            f"like_count_{post_id}": 0,
            f"comment_count_{post_id}": 0,
            f"share_count_{post_id}": 0,
            f"repost_count_{post_id}": 0,
            f"save_count_{post_id}": 0
        })
        
        # Rest of your setup
        mock_container_holder = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_holder
        
        col_like = MagicMock()
        col_like.button.return_value = True  # Simulate clicking like button
        other_cols = [MagicMock() for _ in range(4)]
        for col in other_cols:
            col.button.return_value = False
        
        # Need to ensure we have the correct set of columns for each call
        mock_columns.side_effect = [
            [MagicMock(), MagicMock(), MagicMock()],  # First call for user info columns
            [col_like] + other_cols,                  # Second call for action buttons
            [MagicMock()] * 5                         # Third call for display counts
        ]
        
        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="test content",
            post_image="test_image.jpg"
        )
        # Check if the like count was incremented
        self.assertEqual(mock_session_state[f"like_count_{post_id}"], 1)
        self.assertEqual(mock_session_state[f"comment_count_{post_id}"], 0)

class TestDisplayActivitySummary(unittest.TestCase):
    """Tests the display_activity_summary function."""

    @patch('streamlit.write')
    def test_no_input(self, mock_write):
        display_activity_summary([])
        mock_write.assert_called_with("No workout data available.")

    # @patch('modules.display_activity_summary')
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

        # result = display_activity_summary(workouts_list=workouts_list)
        # mock_display.assert_called_once_with(workouts_list=workouts_list)
        # self.assertEqual(result, fake_response)

class TestDisplayGenAiAdvice(unittest.TestCase):
    @patch("streamlit.image")
    @patch("streamlit.markdown")
    @patch("streamlit.write")
    @patch("modules.get_genai_advice")
    def test_display_genai_advice_with_image(self, mock_get_advice, mock_write, mock_markdown, mock_image):
        mock_get_advice.return_value = {
            "advice_id": "test123",
            "timestamp": "2025-04-03 12:15:35",
            "content": "This is a mocked AI response.",
            "image": "https://picsum.photos/200/300"
        }

        display_genai_advice(
            timestamp="2023-01-01 12:00:00",
            content="What’s some good advice?",
            image="https://picsum.photos/200/300"
        )

        # Check genAI was called with content
        mock_get_advice.assert_called_once_with("What’s some good advice?")

        # Check streamlit rendering calls
        mock_markdown.assert_any_call("### 🌟 AI-Generated Advice")
        mock_write.assert_any_call("🕒 **Timestamp:** 2023-01-01 12:00:00")
        mock_markdown.assert_any_call("💬 **Advice:** This is a mocked AI response.")
        mock_image.assert_called_once_with("https://picsum.photos/200/300", use_container_width=True)

    @patch("streamlit.image")
    @patch("streamlit.markdown")
    @patch("streamlit.write")
    @patch("modules.get_genai_advice")
    def test_display_genai_advice_without_image(self, mock_get_advice, mock_write, mock_markdown, mock_image):
        mock_get_advice.return_value = {
            "advice_id": "test124",
            "timestamp": "2023-01-01 12:00:00",
            "content": "Advice with no image.",
            "image": None
        }

        display_genai_advice(
            timestamp="2023-01-01 12:00:00",
            content="Just give me advice.",
            image=None
        )

        # Check genAI was called with content
        mock_get_advice.assert_called_once_with("Just give me advice.")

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
        self.assertEqual(at.subheader[0].value, "Recent Workouts")

    def test_display_recent_workouts_with_empty_data(self):
        def test_app():
            from modules import display_recent_workouts
            display_recent_workouts([])
        at = AppTest.from_function(test_app)
        at.run()
        self.assertEqual(at.subheader[0].value, "Recent Workouts")

if __name__ == "__main__":
    unittest.main()
