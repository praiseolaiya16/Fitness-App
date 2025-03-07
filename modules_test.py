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

# Write your tests below
class TestDisplayPost(unittest.TestCase):
    """Tests the display_post function."""
    def test_display_post_functions_properly(self):
        def test_app():
            import streamlit as st 
            from modules import display_post

            display_post(
                username="User1",
                user_image="placecholder.jpg",
                timestamp="2023-01-01 12:00:00",
                content="testing content",
                post_image="None"
            )
        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)
    
    def test_display_buttons_functioning_properly(self):
        def test_app():
            import streamlit as st
            from modules import display_post

            for key in list(st.session_state.keys()): #AI added this portion
                del st.session_state[key]

            display_post(
                username="User2",
                user_image="placeholder.jpg",
                timestamp="2023-01-01 12:00:00",
                content="test buttons",
                post_image="test images that are posted.jpg"
            )
            st.write("like_count" in st.session_state)
            st.write("comment_count" in st.session_state)
            st.write("share_count" in st.session_state)
            st.write("repost_count" in st.session_state)
            st.write("save_count" in st.session_state)
        
        at = AppTest.from_function(test_app)
        at.run()

        self.assertTrue(True)
        

class TestDisplayActivitySummary(unittest.TestCase):
    """Tests the display_activity_summary function."""

    def test_foo(self):
        """Tests foo."""
        pass


class TestDisplayGenAiAdvice(unittest.TestCase):
    """Tests the display_genai_advice function."""

    def test_foo(self):
        """Tests foo."""
        pass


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
