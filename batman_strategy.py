import pandas as pd
import numpy as np

class BatmanStrategy:
    """
    Implements the Batman options trading strategy as described in the video transcript.
    This is a zero-adjustment monthly options strategy for the Nifty index.
    """

    def __init__(self, underlying="NIFTY", expiry="monthly", profit_target=0.02, stop_loss=0.025, max_credit_pct=0.06):
        """
        Initializes the BatmanStrategy with the given parameters.
        """
        self.underlying = underlying
        self.expiry = expiry
        self.profit_target_pct = profit_target
        self.stop_loss_pct = stop_loss
        self.max_credit_pct = max_credit_pct
        self.strikes = {}
        self.net_credit = 0
        self.capital_at_risk = 0

    def select_strikes(self, spot_price):
        """
        Determines the six strike prices for the Batman strategy based on the spot price.
        """
        self.strikes = {
            "call_buy_1": spot_price + 400,
            "call_sell_3": spot_price + 200,
            "call_buy_2": spot_price + 800,
            "put_buy_1": spot_price - 400,
            "put_sell_3": spot_price - 200,
            "put_buy_2": spot_price - 800,
        }
        return self.strikes

    def calculate_net_credit(self, premiums):
        """
        Calculates the net credit received from the options premiums.
        """
        self.net_credit = (premiums["call_sell_3"] * 3 + premiums["put_sell_3"] * 3) - \
                          (premiums["call_buy_1"] * 1 + premiums["call_buy_2"] * 2 + \
                           premiums["put_buy_1"] * 1 + premiums["put_buy_2"] * 2)
        return self.net_credit

    def calculate_capital_at_risk(self):
        """
        Calculates the capital at risk for the strategy.
        This is a simplified calculation and may not be accurate.
        """
        # A more accurate calculation would involve the margin requirements for the short options.
        self.capital_at_risk = (self.strikes["call_sell_3"] - self.strikes["call_buy_1"]) * 100 # Approximate
        return self.capital_at_risk

    def check_entry_conditions(self):
        """
        Checks if the entry conditions for the strategy are met.
        """
        return self.net_credit / self.capital_at_risk <= self.max_credit_pct

    def calculate_pnl_at_expiry(self, spot_price_at_expiry):
        """
        Calculates the profit and loss of the Batman strategy at expiry.
        """
        pnl = 0
        pnl += max(0, spot_price_at_expiry - self.strikes["call_buy_1"]) * 1
        pnl -= max(0, spot_price_at_expiry - self.strikes["call_sell_3"]) * 3
        pnl += max(0, spot_price_at_expiry - self.strikes["call_buy_2"]) * 2
        pnl += max(0, self.strikes["put_buy_1"] - spot_price_at_expiry) * 1
        pnl -= max(0, self.strikes["put_sell_3"] - spot_price_at_expiry) * 3
        pnl += max(0, self.strikes["put_buy_2"] - spot_price_at_expiry) * 2
        pnl += self.net_credit

        profit_target = self.profit_target_pct * self.capital_at_risk
        stop_loss = -self.stop_loss_pct * self.capital_at_risk

        if pnl > profit_target:
            pnl = profit_target
        elif pnl < stop_loss:
            pnl = stop_loss

        return pnl
