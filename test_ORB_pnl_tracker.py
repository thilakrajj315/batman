import unittest
import os
import pandas as pd
from ORB_pnl_tracker import PNLTracker

class TestPNLTracker(unittest.TestCase):

    def setUp(self):
        self.test_file = "test_pnl.xlsx"
        self.tracker = PNLTracker(self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_record_trade(self):
        self.tracker.record_trade("NIFTY_CE_17500", 100, 110)
        self.assertEqual(len(self.tracker.df), 1)
        self.assertEqual(self.tracker.df.iloc[0]['PNL'], 10)

    def test_daily_pnl(self):
        self.tracker.record_trade("NIFTY_CE_17500", 100, 110)
        self.tracker.record_trade("NIFTY_PE_17500", 100, 90)
        self.assertEqual(self.tracker.get_daily_pnl(), 0)

    def test_monthly_pnl(self):
        self.tracker.record_trade("NIFTY_CE_17500", 100, 120)
        self.tracker.record_trade("NIFTY_PE_17500", 100, 120)
        self.assertEqual(self.tracker.get_monthly_pnl(), 40)

    def test_save_and_load(self):
        self.tracker.record_trade("NIFTY_CE_17500", 100, 110)
        del self.tracker

        # Create a new instance to load from the file
        new_tracker = PNLTracker(self.test_file)
        self.assertEqual(len(new_tracker.df), 1)

if __name__ == '__main__':
    unittest.main()
