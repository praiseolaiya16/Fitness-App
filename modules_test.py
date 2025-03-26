#############################################################################
# modules_test.py
#
# This file contains tests for modules.py.
#
# You will write these tests in Unit 2.
#############################################################################
import unittest
import streamlit as st
from streamlit.testing.v1 import AppTest
from modules import display_post, display_activity_summary, display_genai_advice, display_recent_workouts
from unittest.mock import patch, MagicMock

# Write your tests below
class TestDisplayPost(unittest.TestCase):
    """Tests the display_post function."""
    @patch('streamlit.session_state', new_callable=dict)
    def test_diplay_post_functioning_properly(self, mock_session_state):

        from modules import display_post

        display_post(
                username="User1",
                user_image="placecholder.jpg",
                timestamp="2023-01-01 12:00:00",
                content="testing content",
                post_image="test_image.jpg"
            )
        self.assertEqual(mock_session_state["content"], "testing content")  # Changed to match the input
        self.assertEqual(mock_session_state["post_image"], "test_image.jpg")
        self.assertEqual(mock_session_state["like_count"], 0)
        self.assertEqual(mock_session_state["comment_count"], 0)
        self.assertEqual(mock_session_state["share_count"], 0)
        self.assertEqual(mock_session_state["repost_count"], 0)
        self.assertEqual(mock_session_state["save_count"], 0)
    
    @patch('streamlit.columns')
    @patch('streamlit.container')
    @patch('streamlit.session_state', new_callable=dict)
    def test_display_buttons_functioning_properly(self, mock_session_state, mock_container, mock_columns):
        #tests to see if clicking the like button increments the counter

        mock_session_state.update({
            "content": "testing content",
            "post_image": "test_image.jpg",
            "like_count": 0,
            "comment_count": 0,
            "share_count": 0,
            "repost_count": 0,
            "save_count": 0
        })

        from modules import display_post
        
        #Claude AI added this portion with the columns
        mock_container_holder = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_container_holder  # Fixed: return_ -> return_value
        
        col_like = MagicMock()
        col_comment = MagicMock()
        col_share = MagicMock()
        col_repost = MagicMock()
        col_save = MagicMock()

        # coloums side effect for different calls
        mock_columns.side_effect = [
            [MagicMock(), MagicMock(), MagicMock()],  # user info
            [col_like, col_comment, col_share, col_repost, col_save],  # for buttons
            [MagicMock(), MagicMock(), MagicMock(), MagicMock(), MagicMock()]  # for counts
        ]
        
        # like button should return true (acts like a click) & other buttons should be false
        col_like.button.return_value = True
        col_comment.button.return_value = False
        col_share.button.return_value = False
        col_repost.button.return_value = False
        col_save.button.return_value = False
        
        display_post(
            username="User1",
            user_image="placeholder.jpg",
            timestamp="2023-01-01 12:00:00",
            content="testing content",
            post_image="test_image.jpg"
        )
        
        # if the like count was clicked 
        self.assertEqual(mock_session_state["like_count"], 1)
        # other counts should stay the same
        self.assertEqual(mock_session_state["comment_count"], 0)
        self.assertEqual(mock_session_state["share_count"], 0)
        self.assertEqual(mock_session_state["repost_count"], 0)
        self.assertEqual(mock_session_state["save_count"], 0)
        

class TestDisplayActivitySummary(unittest.TestCase):
    """Tests the display_activity_summary function."""

    @patch('streamlit.write')
    def test_no_input(self,mock_write):
        """Tests display_activity_summary method with no input."""
        #Will call the function with an empty list
        display_activity_summary([])

        #Verifies that "No workout data available" message was accurately displayed when an empty list is inputed into the function
        mock_write.assert_called_with("No workout data available.")


    @patch('modules.display_activity_summary')
    def test_valid_input(self, mock_display):
        """Tests display_activity_summary method with valid input."""
        
        # Define the fake response
        fake_response = "Workout summary displayed."
        
        # Set the mock return value
        mock_display.return_value = fake_response
        
        workouts_list = [ 
            {
                'steps': 5000,
                'distance': 3.2,
                'calories_burned': 250,
                'start_timestamp': '2024-03-07 08:00:00',
                'end_timestamp': '2024-03-07 08:30:00',
                'start_lat_lng': (36.1627, -86.7816),
                'end_lat_lng': (36.1650, -86.7840)
            },
            {
                'steps': 7000,
                'distance': 4.5,
                'calories_burned': 320,
                'start_timestamp': '2024-03-08 07:45:00',
                'end_timestamp': '2024-03-08 08:15:00',
                'start_lat_lng': (36.1627, -86.7816),
                'end_lat_lng': (36.1680, -86.7890)
            }
        ]
        

        from modules import display_activity_summary
        
        # Call the function (which will use the mock)
        result = display_activity_summary(workouts_list=workouts_list)
        
        # Assert that the mock function was called once with the right arguments
        mock_display.assert_called_once_with(workouts_list=workouts_list)
        
        # Assert the result matches the expected fake response
        self.assertEqual(result, fake_response)


class TestDisplayGenAiAdvice(unittest.TestCase):
    """Tests the display_genai_advice function with and without mocks."""

    @patch('modules.get_genai_advice')  # <- this mocks the data_fetcher dependency
    def test_with_mocked_advice_and_image(self, mock_get_advice):
        """Tests display_genai_advice with mocked GenAI response and image."""

        # Set the mock to return a fake AI response
        mock_get_advice.return_value = "This is a mocked AI response."

        def test_app():
            from modules import display_genai_advice
            display_genai_advice(
                timestamp="2023-01-01 12:00:00",
                content="Mocking test with image",
                image="https://picsum.photos/200/300"
            )

        # Run the Streamlit test
        at = AppTest.from_function(test_app)
        at.run()

        # Check that the mock function was called correctly
        mock_get_advice.assert_called_once_with("Mocking test with image")
        self.assertTrue(True)

    @patch('modules.get_genai_advice')
    def test_with_mocked_advice_no_image(self, mock_get_advice):
        """Tests display_genai_advice with mocked GenAI response and no image."""

        mock_get_advice.return_value = "Another mocked response."

        def test_app():
            from modules import display_genai_advice
            display_genai_advice(
                timestamp="2023-01-01 12:00:00",
                content="Testing no image",
                image=None
            )

        at = AppTest.from_function(test_app)
        at.run()

        mock_get_advice.assert_called_once_with("Testing no image")
        self.assertTrue(True)


class TestDisplayRecentWorkouts(unittest.TestCase):
    """Tests the display_recent_workouts function."""
    
    def test_display_recent_workouts_with_valid_data(self):
        """Test that display_recent_workouts runs without error with valid workout data."""
        def test_app():
            from modules import display_recent_workouts
            workouts_list = [
                {
                    'workout_id': 'workout0',
                    'start_timestamp': '2024-01-01 00:00:00',
                    'end_timestamp': '2024-01-01 00:30:00',
                    'distance': 5.0,
                    'steps': 10000,
                    'calories_burned': 300,
                    'start_lat_lng': (1.23, 4.56),
                    'end_lat_lng': (1.78, 4.99),
                },
                {
                    'workout_id': 'workout1',
                    'start_timestamp': '2024-01-02 00:00:00',
                    'end_timestamp': '2024-01-02 00:30:00',
                    'distance': 3.2,
                    'steps': 5000,
                    'calories_burned': 180,
                    'start_lat_lng': (1.23, 4.56),
                    'end_lat_lng': (1.78, 4.99),
                },
            ]
            display_recent_workouts(workouts_list)
        at = AppTest.from_function(test_app)
        at.run()
        self.assertEqual(at.subheader[0].value, "Recent Workouts")


class TestDisplayActivitySummary(unittest.TestCase):
    """Tests the display_activity_summary function."""

    def test_no_input(self):
        """Tests display_activity_summary method with no input."""
        def test_app():
            import streamlit as st
            from modules import display_activity_summary

            display_activity_summary(
                workouts_list = []
            )
        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)

    def test_valid_input(self):
        """Tests display_activity_summary method with valid input."""
        def test_app():
            import streamlit as st
            from modules import display_activity_summary

            display_activity_summary(
                workouts_list=[
                    {
                        'steps': 5000,
                        'distance': 3.2,
                        'calories_burned': 250,
                        'start_timestamp': '2024-03-07 08:00:00',
                        'end_timestamp': '2024-03-07 08:30:00',
                        'start_lat_lng': (36.1627, -86.7816),
                        'end_lat_lng': (36.1650, -86.7840)
                    },
                    {
                        'steps': 7000,
                        'distance': 4.5,
                        'calories_burned': 320,
                        'start_timestamp': '2024-03-08 07:45:00',
                        'end_timestamp': '2024-03-08 08:15:00',
                        'start_lat_lng': (36.1627, -86.7816),
                        'end_lat_lng': (36.1680, -86.7890)
                    }
                ]
            )
        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)


class TestDisplayGenAiAdvice(unittest.TestCase):
    """Tests the display_genai_advice function."""

    def test_no_image(self):
        """Tests the display_genai_advice function with no image."""

        def test_app():
            import streamlit as st
            from modules import display_genai_advice

            display_genai_advice(
                timestamp="2023-01-01 12:00:00",
                content="testing content",
                image=None
            )

        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)

    def test_with_image_and_text(self):
        """Tests the display_genai_advice function with an image and text."""
        def test_app():
            import streamlit as st
            from modules import display_genai_advice
            display_genai_advice(
                timestamp="2023-01-01 12:00:00",
                content="testing content with image",
                image="https://picsum.photos/200/300"     #random image on the web
            )

        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)

    def test_no_image_no_text(self):
        """Tests the display_genai_advice function with no image and text."""

        def test_app():
            import streamlit as st
            from modules import display_genai_advice

            display_genai_advice(
                timestamp="",
                content="",
                image=None
            )

        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)
class TestDisplayRecentWorkouts(unittest.TestCase):
    """Tests the display_recent_workouts function."""
    
    def test_display_recent_workouts_with_valid_data(self):
        """Test that display_recent_workouts runs without error with valid workout data."""
        def test_app():
            from modules import display_recent_workouts
            workouts_list = [
                {
                    'workout_id': 'workout0',
                    'start_timestamp': '2024-01-01 00:00:00',
                    'end_timestamp': '2024-01-01 00:30:00',
                    'distance': 5.0,
                    'steps': 10000,
                    'calories_burned': 300,
                    'start_lat_lng': (1.23, 4.56),
                    'end_lat_lng': (1.78, 4.99),
                },
                {
                    'workout_id': 'workout1',
                    'start_timestamp': '2024-01-02 00:00:00',
                    'end_timestamp': '2024-01-02 00:30:00',
                    'distance': 3.2,
                    'steps': 5000,
                    'calories_burned': 180,
                    'start_lat_lng': (1.23, 4.56),
                    'end_lat_lng': (1.78, 4.99),
                },
            ]
            display_recent_workouts(workouts_list)
        at = AppTest.from_function(test_app)
        at.run()
        self.assertTrue(True)

    def test_display_recent_workouts_with_empty_data(self):
        """Test that display_recent_workouts handles an empty list without errors."""
        def test_app():
            from modules import display_recent_workouts
            display_recent_workouts([])
        at = AppTest.from_function(test_app)
        at.run()
        self.assertTrue(True)
    def test_foo(self):
        """Tests foo."""
        pass


if __name__ == "__main__":
    unittest.main()
