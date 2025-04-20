import unittest
from unittest.mock import patch, MagicMock
import datetime
import pytz
from hydration_data_fetcher import get_user_hydration_data, add_water_entry, update_daily_goal, get_total_hydration_today

class TestHydrationDataFetcher(unittest.TestCase):
    @patch('google.cloud.bigquery.Client')
    def test_get_user_hydration_data(self, mock_client):
        """Test fetching hydration data from BigQuery."""
        # Mock the query results for today's hourly data
        mock_hourly_query_job = MagicMock()
        mock_hourly_row1 = MagicMock()
        mock_hourly_row1.entry_hour = 8
        mock_hourly_row1.total_amount = 250
        
        mock_hourly_row2 = MagicMock()
        mock_hourly_row2.entry_hour = 10
        mock_hourly_row2.total_amount = 300
        
        mock_hourly_query_job.result.return_value = [mock_hourly_row1, mock_hourly_row2]
        
        # Mock the query results for today's total
        mock_total_query_job = MagicMock()
        mock_total_row = MagicMock()
        mock_total_row.total_amount = 550
        mock_total_row.goal_amount = 2500
        mock_total_query_job.result.return_value = [mock_total_row]
        
        # Mock the query results for daily average
        mock_avg_query_job = MagicMock()
        mock_avg_row = MagicMock()
        mock_avg_row.avg_amount = 600.0
        mock_avg_row.goal_amount = 2500
        mock_avg_query_job.result.return_value = [mock_avg_row]
        
        # Mock the query results for weekly total
        mock_weekly_query_job = MagicMock()
        mock_weekly_row = MagicMock()
        mock_weekly_row.total_amount = 4200
        mock_weekly_row.goal_amount = 17500
        mock_weekly_query_job.result.return_value = [mock_weekly_row]
        
        # Mock the query results for drink log
        mock_log_query_job = MagicMock()
        mock_log_row1 = MagicMock()
        mock_log_row1.timestamp = datetime.datetime(2025, 4, 19, 8, 30, 0, tzinfo=pytz.UTC)
        mock_log_row1.amount_ml = 250
        
        mock_log_row2 = MagicMock()
        mock_log_row2.timestamp = datetime.datetime(2025, 4, 19, 10, 15, 0, tzinfo=pytz.UTC)
        mock_log_row2.amount_ml = 300
        
        mock_log_query_job.result.return_value = [mock_log_row1, mock_log_row2]
        
        # Set up the mock client to return our mock query jobs in sequence
        mock_client.return_value.query.side_effect = [
            mock_hourly_query_job,
            mock_total_query_job,
            mock_avg_query_job,
            mock_weekly_query_job,
            mock_log_query_job
        ]
        
        # Call the function
        result = get_user_hydration_data("user1")
        
        # Verify the client was called with the right parameters
        self.assertEqual(mock_client.return_value.query.call_count, 5)
        
        # Verify the result contains the expected data
        self.assertEqual(result["today_intake"], 550)
        self.assertEqual(result["today_goal"], 2500)
        self.assertEqual(result["daily_intake"], 600)
        self.assertEqual(result["daily_goal"], 2500)
        self.assertEqual(result["average_intake"], 600)
        self.assertEqual(result["average_goal"], 2500)
        self.assertEqual(result["week_intake"], 4200)
        self.assertEqual(result["week_goal"], 17500)
        
        # Verify drink log
        self.assertEqual(len(result["drink_log"]), 2)
        self.assertEqual(result["drink_log"][0]["amount"], 250)
        self.assertEqual(result["drink_log"][0]["time"], "8:30 am")
        self.assertEqual(result["drink_log"][1]["amount"], 300)
        self.assertEqual(result["drink_log"][1]["time"], "10:15 am")
        
        # Verify hourly consumption
        self.assertEqual(len(result["hourly_consumption"]), 18)  # 6am to 11pm
        
        # Should have data at the 8am and 10am slots
        self.assertEqual(result["hourly_consumption"][2]["hour"], "8 am")
        self.assertEqual(result["hourly_consumption"][2]["amount"], 250)
        self.assertEqual(result["hourly_consumption"][4]["hour"], "10 am")
        self.assertEqual(result["hourly_consumption"][4]["amount"], 300)
    
    @patch('google.cloud.bigquery.Client')
    def test_add_water_entry_success(self, mock_client):
        """Test adding a water entry to BigQuery."""
        # Mock the query result for getting the goal amount
        mock_goal_query_job = MagicMock()
        mock_goal_row = MagicMock()
        mock_goal_row.goal_amount = 2500
        mock_goal_query_job.result.return_value = [mock_goal_row]
        
        # Mock the insert_rows_json method to return no errors (success)
        mock_client.return_value.query.return_value = mock_goal_query_job
        mock_client.return_value.insert_rows_json.return_value = []
        
        # Call the function
        result = add_water_entry("user1", 250)
        
        # Verify the client was called correctly
        mock_client.return_value.query.assert_called_once()
        mock_client.return_value.insert_rows_json.assert_called_once()
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify the data being inserted
        table_id, rows = mock_client.return_value.insert_rows_json.call_args[0]
        self.assertEqual(table_id, "section-a6-dream-team.ISE.HydrationTracking")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["user_id"], "user1")
        self.assertEqual(rows[0]["amount_ml"], 250)
        self.assertEqual(rows[0]["daily_goal_ml"], 2500)
    
    @patch('google.cloud.bigquery.Client')
    def test_add_water_entry_failure(self, mock_client):
        """Test adding a water entry to BigQuery when an error occurs."""
        # Mock the query result for getting the goal amount
        mock_goal_query_job = MagicMock()
        mock_goal_row = MagicMock()
        mock_goal_row.goal_amount = 2500
        mock_goal_query_job.result.return_value = [mock_goal_row]
        
        # Mock the insert_rows_json method to return errors (failure)
        mock_client.return_value.query.return_value = mock_goal_query_job
        mock_client.return_value.insert_rows_json.return_value = ["Error inserting row"]
        
        # Call the function
        result = add_water_entry("user1", 250)
        
        # Verify the client was called correctly
        mock_client.return_value.query.assert_called_once()
        mock_client.return_value.insert_rows_json.assert_called_once()
        
        # Verify the result is False due to the errors
        self.assertFalse(result)
    
    @patch('google.cloud.bigquery.Client')
    def test_update_daily_goal(self, mock_client):
        """Test updating the daily goal in BigQuery."""
        # Mock the query job
        mock_query_job = MagicMock()
        mock_client.return_value.query.return_value = mock_query_job
        
        # Call the function
        result = update_daily_goal("user1", 3000)
        
        # Verify the client was called correctly
        mock_client.return_value.query.assert_called_once()
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify the SQL query contains the UPDATE statement
        query_arg = mock_client.return_value.query.call_args[0][0]
        self.assertIn("UPDATE", query_arg)
        self.assertIn("SET daily_goal_ml = @newGoal", query_arg)
    
    @patch('google.cloud.bigquery.Client')
    def test_get_total_hydration_today_with_data(self, mock_client):
        """Test getting total hydration for today when data exists."""
        # Mock the query result
        mock_query_job = MagicMock()
        mock_row = MagicMock()
        mock_row.total_amount = 1200
        mock_query_job.result.return_value = [mock_row]
        mock_client.return_value.query.return_value = mock_query_job
        
        # Call the function
        result = get_total_hydration_today("user1")
        
        # Verify the client was called correctly
        mock_client.return_value.query.assert_called_once()
        
        # Verify the result
        self.assertEqual(result, 1200)
    
    @patch('google.cloud.bigquery.Client')
    def test_get_total_hydration_today_no_data(self, mock_client):
        """Test getting total hydration for today when no data exists."""
        # Mock the query result with no total
        mock_query_job = MagicMock()
        mock_row = MagicMock()
        mock_row.total_amount = None
        mock_query_job.result.return_value = [mock_row]
        mock_client.return_value.query.return_value = mock_query_job
        
        # Call the function
        result = get_total_hydration_today("user1")
        
        # Verify the client was called correctly
        mock_client.return_value.query.assert_called_once()
        
        # Verify the result is 0 when no data exists
        self.assertEqual(result, 0)

if __name__ == "__main__":
    unittest.main()