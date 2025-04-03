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
        self.assertEqual(mock_session_state["content"], "test content")
        self.assertEqual(mock_session_state["post_image"], "test_image.jpg")
        self.assertEqual(mock_session_state["like_count"], 0)

    @patch('streamlit.columns')
    @patch('streamlit.container')
    @patch('streamlit.session_state', new_callable=dict)
    def test_display_buttons_increment_like(self, mock_session_state, mock_container, mock_columns):
        mock_session_state.update({
            "content": "test content",
            "post_image": "test_image.jpg",
            "like_count": 0,
            "comment_count": 0,
            "share_count": 0,
            "repost_count": 0,
            "save_count": 0
        })

        mock_container_holder = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_holder

        col_like = MagicMock()
        col_like.button.return_value = True
        other_cols = [MagicMock() for _ in range(4)]
        for col in other_cols:
            col.button.return_value = False

        mock_columns.side_effect = [
            [MagicMock(), MagicMock(), MagicMock()],
            [col_like] + other_cols,
            [MagicMock()] * 5
        ]

        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="test content",
            post_image="test_image.jpg"
        )

        self.assertEqual(mock_session_state["like_count"], 1)
        self.assertEqual(mock_session_state["comment_count"], 0)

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
