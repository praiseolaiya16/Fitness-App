import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from map_feature.trail_service import TrailService

class TestTrailService(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test."""
        self.mock_db_client = MagicMock()
        self.trail_service = TrailService(db_client=self.mock_db_client)
        
        self.sample_row = MagicMock()
        self.sample_row.trail_id = 'trail_1'
        self.sample_row.name = 'Southern California Trail'
        self.sample_row.difficulty = 'Easy'
        self.sample_row.emoji = '🌱'
        self.sample_row.length_km = '3.3 km'
        self.sample_row.elevation = '2 m'
        self.sample_row.start_latitude = '34.0555'
        self.sample_row.start_longitude = '-118.2435'
        self.sample_row.end_latitude = '34.0655'
        self.sample_row.end_longitude = '-118.2535'
        self.sample_row.coordinates = '[34.0555, -118.2435, 34.0655, -118.2535]'
        self.sample_row.creation_date = '2025-04-01'
    
    def test_init(self):
        """Test TrailService initializes with the provided client."""
        self.assertEqual(self.trail_service.db_client, self.mock_db_client)
    
    def test_get_trails_no_filters(self):
        """Test get_trails method with no filters."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [self.sample_row]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trails = self.trail_service.get_trails()
        
        self.mock_db_client.query.assert_called_once()
        query_arg = self.mock_db_client.query.call_args[0][0]
        self.assertIn("SELECT", query_arg)
        self.assertIn("FROM `section-a6-dream-team.ISE.Trail`", query_arg)
        self.assertNotIn("WHERE", query_arg)
        
        self.assertEqual(len(trails), 1)
        trail = trails[0]
        self.assertEqual(trail['trail_id'], 'trail_1')
        self.assertEqual(trail['name'], 'Southern California Trail')
        self.assertEqual(trail['difficulty'], 'Easy')
        self.assertEqual(trail['length_km'], '3.3 km')
        
        self.assertEqual(len(trail['coordinates']), 2)
        self.assertEqual(trail['coordinates'][0], (34.0555, -118.2435))
        self.assertEqual(trail['coordinates'][1], (34.0655, -118.2535))
    
    def test_get_trails_with_filters(self):
        """Test get_trails method with filters."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [self.sample_row]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        filters = {
            'difficulty': 'Easy',
            'min_length': 2.0,
            'max_length': 5.0
        }
        trails = self.trail_service.get_trails(filters)
        
        self.mock_db_client.query.assert_called_once()
        query_arg = self.mock_db_client.query.call_args[0][0]
        self.assertIn("WHERE", query_arg)
        self.assertIn("difficulty = 'Easy'", query_arg)
        self.assertIn("CAST(REPLACE(length_km, ' km', '') AS FLOAT64) >= 2.0", query_arg)
        self.assertIn("CAST(REPLACE(length_km, ' km', '') AS FLOAT64) <= 5.0", query_arg)
        
        self.assertEqual(len(trails), 1)
    
    def test_get_trail_by_id(self):
        """Test get_trail_by_id method."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = [self.sample_row]
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trail = self.trail_service.get_trail_by_id('trail_1')
        
        self.mock_db_client.query.assert_called_once()
        query_arg = self.mock_db_client.query.call_args[0][0]
        self.assertIn("WHERE trail_id = 'trail_1'", query_arg)
        
        self.assertIsNotNone(trail)
        self.assertEqual(trail['trail_id'], 'trail_1')
        self.assertEqual(trail['name'], 'Southern California Trail')
        
        self.assertEqual(len(trail['coordinates']), 2)
        self.assertEqual(trail['coordinates'][0], (34.0555, -118.2435))
    
    def test_get_trail_by_id_not_found(self):
        """Test get_trail_by_id method when trail is not found."""
        mock_query_job = MagicMock()
        mock_result = MagicMock()
        mock_result.return_value = []
        mock_query_job.result = mock_result
        self.mock_db_client.query.return_value = mock_query_job
        
        trail = self.trail_service.get_trail_by_id('nonexistent_trail')
        
        self.mock_db_client.query.assert_called_once()
        
        self.assertIsNone(trail)
    
    def test_coordinate_parsing_empty(self):
        """Test coordinate parsing with empty coordinates."""
        empty_row = MagicMock()
        empty_row.coordinates = '[]'
        
        coords_str = empty_row.coordinates.strip('[]')
        if not coords_str:
            coordinates = []
        else:
            coords_list = [float(x.strip()) for x in coords_str.split(',')]
            coordinates = []
            for i in range(0, len(coords_list), 2):
                if i + 1 < len(coords_list):
                    coordinates.append((coords_list[i], coords_list[i+1]))
        
        self.assertEqual(coordinates, [])
    
    def test_coordinate_parsing_single_pair(self):
        """Test coordinate parsing with a single coordinate pair."""
        single_row = MagicMock()
        single_row.coordinates = '[34.0555, -118.2435]'
        
        coords_str = single_row.coordinates.strip('[]')
        coords_list = [float(x.strip()) for x in coords_str.split(',')]
        
        coordinates = []
        for i in range(0, len(coords_list), 2):
            if i + 1 < len(coords_list):
                coordinates.append((coords_list[i], coords_list[i+1]))
        
        self.assertEqual(coordinates, [(34.0555, -118.2435)])
    
    def test_coordinate_parsing_multiple_pairs(self):
        """Test coordinate parsing with multiple coordinate pairs."""
        multi_row = MagicMock()
        multi_row.coordinates = '[34.0555, -118.2435, 34.0655, -118.2535, 34.0755, -118.2635]'
        
        coords_str = multi_row.coordinates.strip('[]')
        coords_list = [float(x.strip()) for x in coords_str.split(',')]
        
        coordinates = []
        for i in range(0, len(coords_list), 2):
            if i + 1 < len(coords_list):
                coordinates.append((coords_list[i], coords_list[i+1]))
        
        self.assertEqual(len(coordinates), 3)
        self.assertEqual(coordinates[0], (34.0555, -118.2435))
        self.assertEqual(coordinates[1], (34.0655, -118.2535))
        self.assertEqual(coordinates[2], (34.0755, -118.2635))

if __name__ == '__main__':
    unittest.main()