#############################################################################
# data_fetcher_test.py
#
# This file contains tests for data_fetcher.py.
#
#############################################################################

import unittest
from data_fetcher import get_user_profile, get_genai_advice, get_user_sensor_data, get_user_workouts, get_user_posts
from unittest.mock import patch, MagicMock
from datetime import datetime
import activity_page
from activity_page import insert_post_into_posts_table

class TestGetUserProfile(unittest.TestCase):
    @patch("data_fetcher.bigquery.Client")
    def test_valid_user_with_friends(self, mock_bigquery_client):
        """Test case when the user exists in BigQuery and has friends."""
        
        mock_client = MagicMock()
        mock_bigquery_client.return_value = mock_client

        # Mock user profile result
        mock_user_row = MagicMock()
        mock_user_row.Name = "Remi"  # Change from full_name to Name
        mock_user_row.Username = "remi_the_rems"  # Change username to Username 
        mock_user_row.DateOfBirth = datetime(1990, 1, 1)  # Change date_of_birth to DateOfBirth
        mock_user_row.ImageUrl = "https://example.com/profile.jpg"  # Change profile_image to ImageUrl

        mock_user_query_job = MagicMock()
        mock_user_query_job.result.return_value = [mock_user_row]

        # Mock friends query result
        mock_friend1 = MagicMock()
        mock_friend1.FriendId = "user2"
        mock_friend2 = MagicMock()
        mock_friend2.FriendId = "user3"
        mock_friends_query_job = MagicMock()
        mock_friends_query_job.result.return_value = [mock_friend1, mock_friend2]

        # Ensure that the two queries happen in the expected order
        mock_client.query.side_effect = [mock_user_query_job, mock_friends_query_job]

        profile = get_user_profile("user1")

        self.assertEqual(profile["full_name"], "Remi")
        self.assertEqual(profile["username"], "remi_the_rems")
        self.assertEqual(profile["date_of_birth"], "1990-01-01")
        self.assertEqual(profile["profile_image"], "https://example.com/profile.jpg")
        self.assertEqual(profile["friends"], ["user2", "user3"])

    @patch("data_fetcher.bigquery.Client")
    def test_valid_user_no_friends(self, mock_bigquery_client):
        """Test case when the user exists in BigQuery but has no friends."""
        
        mock_client = MagicMock()
        mock_bigquery_client.return_value = mock_client

        # Mock user profile result
        mock_user_row = MagicMock()
        mock_user_row.Name = "Alice"
        mock_user_row.Username = "alice_wonder"
        mock_user_row.DateOfBirth = datetime.strptime("1985-05-15", "%Y-%m-%d")
        mock_user_row.ImageUrl = "https://example.com/alice.jpg"

        mock_user_query_job = MagicMock()
        mock_user_query_job.result.return_value = [mock_user_row]

        # Mock empty friends query result
        mock_friends_query_job = MagicMock()
        mock_friends_query_job.result.return_value = []

        # Ensure that the two queries happen in the expected order
        mock_client.query.side_effect = [mock_user_query_job, mock_friends_query_job]

        profile = get_user_profile("alice_user")

        self.assertEqual(profile["full_name"], "Alice")
        self.assertEqual(profile["username"], "alice_wonder")
        self.assertEqual(profile["date_of_birth"], "1985-05-15")
        self.assertEqual(profile["profile_image"], "https://example.com/alice.jpg")
        self.assertEqual(profile["friends"], [])

        
class TestGetGenAIAdvice(unittest.TestCase):    
    @patch('vertexai.init')
    @patch('vertexai.generative_models.GenerativeModel')
    @patch('random.random')
    @patch('random.choice')
    def test_successful_advice_generation_with_workouts(self, mock_random_choice, mock_random, mock_generative_model, mock_vertexai_init):
        """Test the happy path with workout data available."""
        
        mock_random.return_value = 0.5  # Less than 0.7, so image will be included
        mock_random_choice.return_value = "https://images.unsplash.com/test-image"
        
        # Mock the imported functions
        with patch('data_fetcher.get_user_profile') as mock_get_profile, \
            patch('data_fetcher.get_user_workouts') as mock_get_workouts:
            
            mock_get_profile.return_value = {
                'full_name': 'Bob Smith',
                'username': 'bobsmith'
            }
            
            mock_get_workouts.return_value = [
                {
                    'workout_id': 'workout1',
                    'start_timestamp': '2025-04-01 07:00:00',
                    'end_timestamp': '2025-04-01 08:00:00',
                    'steps': 8000,
                    'distance': 5.0,
                    'calories_burned': 400
                },
                {
                    'workout_id': 'workout2',
                    'start_timestamp': '2025-04-01 09:00:00',
                    'end_timestamp': '2025-04-01 10:00:00',
                    'steps': 10000,
                    'distance': 6.5,
                    'calories_burned': 500
                }
            ]
            
            result = get_genai_advice("user2")
            
            # Assertions - only check that content exists and is a string
            self.assertTrue(isinstance(result["content"], str))
            self.assertTrue(len(result["content"]) > 0)
            self.assertEqual(result["image"], "https://images.unsplash.com/test-image")
            self.assertTrue("advice_id" in result)
            self.assertTrue("timestamp" in result)
            
            # Verify only that the function was called
            mock_get_profile.assert_called_once_with("user2")
            mock_get_workouts.assert_called_once_with("user2")
    
    @patch('random.random')
    @patch('random.choice')
    def test_advice_generation_exception_handling(self, mock_random_choice, mock_random):
        """Test error handling when the API call fails."""
        mock_random.return_value = 0.5  # Less than 0.7, so image will be included
        mock_random_choice.return_value = "https://images.unsplash.com/test-image"
        
        # Mock the imported functions to simulate normal behavior
        with patch('data_fetcher.get_user_profile') as mock_get_profile, \
             patch('data_fetcher.get_user_workouts') as mock_get_workouts, \
             patch('vertexai.init', side_effect=Exception("API Error")):  # Force exception
            
            # Setup return values
            mock_get_profile.return_value = {
                'full_name': 'Charlie Brown',
                'username': 'charlieb'
            }
            
            mock_get_workouts.return_value = [
                {
                    'workout_id': 'workout3',
                    'steps': 7000,
                    'distance': 4.0,
                    'calories_burned': 350
                }
            ]
            
            result = get_genai_advice("user3")
            
            # Assertions - should get fallback message
            self.assertEqual(result["content"], "Keep up the good work on your fitness journey! Your dedication is inspiring.")
            self.assertEqual(result["image"], "https://images.unsplash.com/test-image")
            self.assertTrue("advice_id" in result)
            self.assertTrue("timestamp" in result)

class TestGetUserSensorData(unittest.TestCase):
    @patch('data_fetcher.bigquery.Client')
    def test_check_bigquery_processes_data(self, mock_client):
    
        mock_query_job = MagicMock() 
        mock_client.return_value.query.return_value = mock_query_job
        
        # rows that simulate query results
        mock_row1 = MagicMock()
        mock_row1.sensor_type = "heart_rate"
        mock_row1.timestamp = datetime(2024, 7, 29, 10, 30, 0)
        mock_row1.data = 75.5
        mock_row1.units = "bpm"
        
        mock_row2 = MagicMock()
        mock_row2.sensor_type = "temperature"
        mock_row2.timestamp = datetime(2024, 7, 29, 10, 31, 0)
        mock_row2.data = 37.2
        mock_row2.units = "°C"
        
        
        mock_query_job.__iter__.return_value = [mock_row1, mock_row2]
        
        # calling function w/ test parameters
        user_id = "user2"
        workout_id = "workout2"
        result = get_user_sensor_data(user_id, workout_id)
        
        
        self.assertEqual(len(result), 2)
        
        # first sensor reading
        self.assertEqual(result[0]['sensor_type'], "heart_rate")
        self.assertEqual(result[0]['timestamp'], "2024-07-29 10:30:00")
        self.assertEqual(result[0]['data'], 75.5)
        self.assertEqual(result[0]['units'], "bpm")
        
        # second sensor reading
        self.assertEqual(result[1]['sensor_type'], "temperature")
        self.assertEqual(result[1]['timestamp'], "2024-07-29 10:31:00")
        self.assertEqual(result[1]['data'], 37.2)
        self.assertEqual(result[1]['units'], "°C")
    
    @patch('data_fetcher.bigquery.Client')
    def test_get_user_sensor_data_empty_output(self, mock_client):
        """ tests that empty results are handled properly """
        mock_query_job = MagicMock()
        mock_client.return_value.query.return_value = mock_query_job

        mock_query_job.__iter__.return_value = []

        user_id = "user99"
        workout_id = "doesn't_exist_workout"
        result = get_user_sensor_data(user_id, workout_id)

        mock_client.return_value.query.assert_called_once()

        query_arg = mock_client.return_value.query.call_args[0][0]
        self.assertIn("@userId", query_arg)
        self.assertIn("@workoutId", query_arg)

        self.assertEqual(result, [])
        self.assertEqual(len(result), 0)

class TestGetUserWorkouts(unittest.TestCase):
    def test_get_user_workouts_returns_correct_data(self):
        # Create a row with attributes matching your query
        row_data = MagicMock()
        row_data.workout_id = "workout1"
        row_data.start_timestamp = "2024-07-29 07:00:00"
        row_data.end_timestamp = "2024-07-29 08:00:00"
        row_data.start_lat = 37.7749
        row_data.start_long = -122.4194
        row_data.end_lat = 37.8049
        row_data.end_long = -122.4210
        row_data.distance = 5.0
        row_data.steps = 8000
        row_data.calories_burned = 400

        rows = [row_data]

        # Simulate a query job that returns the row
        query_job = MagicMock()
        query_job.result.return_value = rows

        with patch("data_fetcher.bigquery.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.query.return_value = query_job
            mock_client_class.return_value = mock_client

            workouts = get_user_workouts("user1")

            # Verify that the function returns the expected data.
            self.assertEqual(len(workouts), 1)
            self.assertEqual(workouts[0]["workout_id"], "workout1")
            self.assertEqual(workouts[0]["start_timestamp"], "2024-07-29 07:00:00")
            self.assertEqual(workouts[0]["end_timestamp"], "2024-07-29 08:00:00")
            self.assertEqual(workouts[0]["start_lat_lng"], (37.7749, -122.4194))
            self.assertEqual(workouts[0]["end_lat_lng"], (37.8049, -122.4210))
            self.assertEqual(workouts[0]["distance"], 5.0)
            self.assertEqual(workouts[0]["steps"], 8000)
            self.assertEqual(workouts[0]["calories_burned"], 400)

class TestGetUserPosts(unittest.TestCase):
    @patch('data_fetcher.bigquery.Client')
    def test_get_user_posts_returns_correct_data(self, mock_client_class):
        row_data = MagicMock()
        row_data.PostId = "post1"
        row_data.AuthorId = "user1"
        row_data.Timestamp = datetime(2025, 4, 5, 12, 0, 0)  
        row_data.Content = "This is a test post"
        row_data.ImageUrl = "https://example.com/test.jpg"

        query_job = MagicMock()
        query_job.result.return_value = [row_data]

        mock_client = MagicMock()
        mock_client.query.return_value = query_job
        mock_client_class.return_value = mock_client
        posts = get_user_posts("user1")
        expected_timestamp = row_data.Timestamp.strftime('%b %d, %Y %I:%M %p')

        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]['post_id'], "post1")
        self.assertEqual(posts[0]['user_id'], "user1")
        self.assertEqual(posts[0]['timestamp'], expected_timestamp)  # Check formatted timestamp
        self.assertEqual(posts[0]['content'], "This is a test post")
        self.assertEqual(posts[0]['image'], "https://example.com/test.jpg")

    @patch('data_fetcher.bigquery.Client')
    def test_get_user_posts_empty(self, mock_client_class):
        """Test get_user_posts returns empty list when no posts exist"""
        query_job = MagicMock()
        query_job.result.return_value = []

        mock_client = MagicMock()
        mock_client.query.return_value = query_job
        mock_client_class.return_value = mock_client

        posts = get_user_posts("user_does_not_exist")

        self.assertEqual(posts, [])


class TestInsertPost(unittest.TestCase):
    @patch('data_fetcher.bigquery.Client')
    def test_insert_post_on_share_steps(self, mock_client_class):
        # Create mock BigQuery client
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        # Mock the insert_rows_json method to return empty list (no errors)
        mock_client.insert_rows_json.return_value = []
        
        # Mock the data
        user_id = "user1"
        content = "Look at this, I walked 5200 steps today!"
        
        # Call the function
        result = insert_post_into_posts_table(
            author_id=user_id,
            content=content
        )
        
        # Verify the function called insert_rows_json with the right parameters
        mock_client.insert_rows_json.assert_called_once()
        
        # The first argument should be the table ID
        args, kwargs = mock_client.insert_rows_json.call_args
        table_id, rows = args
        
        self.assertEqual(table_id, "section-a6-dream-team.ISE.Posts")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["AuthorId"], user_id)
        self.assertEqual(rows[0]["Content"], content)
        self.assertIsNotNone(rows[0]["PostId"])  # Should have generated a UUID
        self.assertIsNotNone(rows[0]["Timestamp"])  # Should have a timestamp

class TestActivityPage(unittest.TestCase):
    @patch('activity_page.get_user_workouts')
    @patch('activity_page.display_activity_summary')
    @patch('activity_page.get_user_sensor_data') 
    def test_activity_page_with_user(self, mock_get_sensor_data, mock_display, mock_get_workouts):
        # Mock workout data with the required 'workout_id' field
        mock_workouts = [
            {
                'workout_id': 'workout123',
                'steps': 5000,
                'distance': 3.2,
                'calories_burned': 250,
                'start_timestamp': '2024-03-07 08:00:00',
                'end_timestamp': '2024-03-07 08:30:00',
                'start_lat_lng': (36.1627, -86.7816),
                'end_lat_lng': (36.1650, -86.7840)
            }
        ]
        mock_get_workouts.return_value = mock_workouts
        
        # Mock sensor data return value (empty is fine for the test)
        mock_get_sensor_data.return_value = None
        
        # Test with user
        activity_page.activity_page("user1")
        
        # Verify the expected function calls
        mock_get_workouts.assert_called_once_with("user1")
        mock_display.assert_called_once_with(mock_workouts)
            
    @patch('activity_page.get_user_workouts')
    @patch('activity_page.display_activity_summary')
    @patch('streamlit.warning')
    def test_activity_page_no_user(self, mock_warning, mock_display, mock_get_workouts):
        # testing no user
        activity_page.activity_page()

       # warning shown 
        mock_warning.assert_called_once()
        
        # other functions aren't being called
        mock_get_workouts.assert_not_called()
        mock_display.assert_not_called()


if __name__ == "__main__":
    unittest.main()
