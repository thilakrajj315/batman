import unittest
from ORB_orb_strategy import ORBStrategy

class TestORBStrategy(unittest.TestCase):

    def setUp(self):
        self.strategy = ORBStrategy(client=None)

    def test_identify_breakout_candidates(self):
        # Bullish candidate: open == low
        candle_data_bullish = {
            "NIFTY_CE_17500": {'into': '100', 'inth': '110', 'intl': '100', 'intc': '108'}
        }
        self.strategy.identify_breakout_candidates(candle_data_bullish)
        self.assertEqual(len(self.strategy.candidates), 1)
        self.assertEqual(self.strategy.candidates[0]['type'], 'bullish')
        self.assertEqual(self.strategy.triggers["NIFTY_CE_17500"]['buy'], 110.0)

        # Bearish candidate: open == high
        self.strategy.candidates = [] # Reset
        candle_data_bearish = {
            "NIFTY_PE_17500": {'into': '110', 'inth': '110', 'intl': '100', 'intc': '102'}
        }
        self.strategy.identify_breakout_candidates(candle_data_bearish)
        self.assertEqual(len(self.strategy.candidates), 1)
        self.assertEqual(self.strategy.candidates[0]['type'], 'bearish')
        self.assertEqual(self.strategy.triggers["NIFTY_PE_17500"]['sell'], 100.0)

    def test_check_trade_entry(self):
        # Set up a buy trigger
        self.strategy.triggers = {"NIFTY_CE_17500": {'buy': 110}}
        live_prices_buy = {"NIFTY_CE_17500": 111}
        trade_signal_buy = self.strategy.check_trade_entry(live_prices_buy)
        self.assertIsNotNone(trade_signal_buy)
        self.assertEqual(trade_signal_buy['type'], 'buy')

        # Set up a sell trigger
        self.strategy.triggers = {"NIFTY_PE_17500": {'sell': 100}}
        live_prices_sell = {"NIFTY_PE_17500": 99}
        trade_signal_sell = self.strategy.check_trade_entry(live_prices_sell)
        self.assertIsNotNone(trade_signal_sell)
        self.assertEqual(trade_signal_sell['type'], 'sell')

if __name__ == '__main__':
    unittest.main()
