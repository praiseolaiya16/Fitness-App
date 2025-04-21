import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from sleep_dashboard import fetch_sleep_data  

class TestFetchSleepData(unittest.TestCase):

    @patch("google.cloud.bigquery.Client")
    def test_fetch_sleep_data_returns_transformed_dataframe(self, mock_client):
        """Test that fetch_sleep_data returns a correctly transformed DataFrame"""
        mock_row1 = MagicMock()
        mock_row1.sleep_date = pd.Timestamp("2025-04-18")
        mock_row1.total_duration_minutes = 480
        mock_row1.deep_sleep_minutes = 90
        mock_row1.light_sleep_minutes = 300
        mock_row1.awake_minutes = 90
        mock_row1.quality_percentage = 85.0
        
        mock_row2 = MagicMock()
        mock_row2.sleep_date = pd.Timestamp("2025-04-19")
        mock_row2.total_duration_minutes = 420
        mock_row2.deep_sleep_minutes = 60
        mock_row2.light_sleep_minutes = 280
        mock_row2.awake_minutes = 80
        mock_row2.quality_percentage = 78.0

        mock_query_job = MagicMock()
        mock_query_job.__iter__.return_value = [mock_row1, mock_row2]
        mock_client.return_value.query.return_value = mock_query_job
        df = fetch_sleep_data("user123")

        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertIn("hours", df.columns)
        self.assertIn("deep_ratio", df.columns)
        self.assertIn("efficiency", df.columns)
        self.assertIn("quality_label", df.columns)

        self.assertAlmostEqual(df.loc[0, "hours"], 8.0)
        self.assertAlmostEqual(df.loc[0, "deep_ratio"], 18.75)
        self.assertEqual(df.loc[0, "quality_label"], "Excellent")
        self.assertEqual(df.loc[1, "quality_label"], "Good")

    @patch("google.cloud.bigquery.Client")
    def test_fetch_sleep_data_returns_empty_dataframe_on_no_data(self, mock_client):
        """Test fetch_sleep_data returns empty DataFrame if query returns nothing"""
        mock_query_job = MagicMock()
        mock_query_job.__iter__.return_value = []
        mock_client.return_value.query.return_value = mock_query_job

        df = fetch_sleep_data("user_no_data")
        self.assertTrue(df.empty)

    @patch("google.cloud.bigquery.Client")
    def test_fetch_sleep_data_handles_exception(self, mock_client):
        """Test fetch_sleep_data handles exceptions gracefully"""
        mock_client.return_value.query.side_effect = Exception("BigQuery error")
        df = fetch_sleep_data("user_fail")
        self.assertTrue(df.empty)

    @patch("google.cloud.bigquery.Client")
    def test_get_quality_label_boundaries(self, mock_client):
        """Test that get_quality_label returns the correct label at the boundaries"""

        mock_row1 = MagicMock()
        mock_row1.sleep_date = pd.Timestamp("2025-04-18")
        mock_row1.total_duration_minutes = 480 
        mock_row1.deep_sleep_minutes = 90
        mock_row1.light_sleep_minutes = 300
        mock_row1.awake_minutes = 90
        mock_row1.quality_percentage = 85.0

        mock_row2 = MagicMock()
        mock_row2.sleep_date = pd.Timestamp("2025-04-19")
        mock_row2.total_duration_minutes = 479 
        mock_row2.deep_sleep_minutes = 90
        mock_row2.light_sleep_minutes = 300
        mock_row2.awake_minutes = 89
        mock_row2.quality_percentage = 85.0

        mock_row3 = MagicMock()
        mock_row3.sleep_date = pd.Timestamp("2025-04-20")
        mock_row3.total_duration_minutes = 420 
        mock_row3.deep_sleep_minutes = 80
        mock_row3.light_sleep_minutes = 280
        mock_row3.awake_minutes = 60
        mock_row3.quality_percentage = 80.0

        mock_row4 = MagicMock()
        mock_row4.sleep_date = pd.Timestamp("2025-04-21")
        mock_row4.total_duration_minutes = 419 
        mock_row4.deep_sleep_minutes = 80
        mock_row4.light_sleep_minutes = 280
        mock_row4.awake_minutes = 59
        mock_row4.quality_percentage = 80.0

        mock_row5 = MagicMock()
        mock_row5.sleep_date = pd.Timestamp("2025-04-22")
        mock_row5.total_duration_minutes = 360  
        mock_row5.deep_sleep_minutes = 70
        mock_row5.light_sleep_minutes = 230
        mock_row5.awake_minutes = 60
        mock_row5.quality_percentage = 75.0

        mock_row6 = MagicMock()
        mock_row6.sleep_date = pd.Timestamp("2025-04-23")
        mock_row6.total_duration_minutes = 359  
        mock_row6.deep_sleep_minutes = 70
        mock_row6.light_sleep_minutes = 229
        mock_row6.awake_minutes = 60
        mock_row6.quality_percentage = 75.0

        mock_row7 = MagicMock()
        mock_row7.sleep_date = pd.Timestamp("2025-04-24")
        mock_row7.total_duration_minutes = 0  
        mock_row7.deep_sleep_minutes = 0
        mock_row7.light_sleep_minutes = 0
        mock_row7.awake_minutes = 0
        mock_row7.quality_percentage = 0.0

        mock_query_job = MagicMock()
        mock_query_job.__iter__.return_value = [mock_row1, mock_row2, mock_row3, mock_row4, mock_row5, mock_row6, mock_row7]
        mock_client.return_value.query.return_value = mock_query_job

        df = fetch_sleep_data("user123")

        self.assertEqual(df.loc[0, "quality_label"], "Excellent")
        self.assertEqual(df.loc[1, "quality_label"], "Good")
        self.assertEqual(df.loc[2, "quality_label"], "Good")
        self.assertEqual(df.loc[3, "quality_label"], "Fair")
        self.assertEqual(df.loc[4, "quality_label"], "Fair")
        self.assertEqual(df.loc[5, "quality_label"], "Poor")
        self.assertEqual(df.loc[6, "quality_label"], "Poor")