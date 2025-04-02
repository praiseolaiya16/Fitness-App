#############################################################################
# data_fetcher_test.py
#
# This file contains tests for data_fetcher.py.
#
#############################################################################

import unittest
from data_fetcher import get_user_profile

class TestDataFetcher(unittest.TestCase):

    def test_get_user_profile_valid_user(self):
        """Test that get_user_profile returns correct data for a valid user_id."""
        user_id = 'user1'
        profile = get_user_profile(user_id)

        self.assertIsInstance(profile, dict)
        self.assertEqual(profile['full_name'], 'Remi')
        self.assertEqual(profile['username'], 'remi_the_rems')
        self.assertIn('date_of_birth', profile)
        self.assertIn('profile_image', profile)
        self.assertIsInstance(profile['friends'], list)

    def test_get_user_profile_invalid_user(self):
        """Test that get_user_profile raises ValueError for an invalid user_id."""
        with self.assertRaises(ValueError):
            get_user_profile('nonexistent_user')

if __name__ == "__main__":
    unittest.main()
