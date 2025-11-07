import pandas as pd
import numpy as np

class BatmanStrategy:
    """
    Implements the Batman options trading strategy.
    This is a zero-adjustment monthly options strategy for the Nifty index.
    """

    def __init__(self, profit_target_pct=0.5, stop_loss_pct=1.0, max_credit_pct=0.06):
        """
        Initializes the BatmanStrategy.
        PnL targets are percentages of the net credit received.
        """
        self.profit_target_pct = profit_target_pct  # e.g., 50% of credit received
        self.stop_loss_pct = stop_loss_pct      # e.g., 100% of credit received
        self.max_credit_pct = max_credit_pct
        self.strikes = {}

    def select_strikes(self, spot_price):
        """
        Determines the six strike prices for the Batman strategy based on the spot price.
        Rounds to the nearest 50 to simulate real Nifty options.
        """
        def round_to_nearest_50(n):
            return int(round(n / 50.0)) * 50

        self.strikes = {
            "call_buy_1": round_to_nearest_50(spot_price + 400),
            "call_sell_3": round_to_nearest_50(spot_price + 200),
            "call_buy_2": round_to_nearest_50(spot_price + 800),
            "put_buy_1": round_to_nearest_50(spot_price - 400),
            "put_sell_3": round_to_nearest_50(spot_price - 200),
            "put_buy_2": round_to_nearest_50(spot_price - 800),
        }
        return self.strikes

    def calculate_net_credit(self, premiums):
        """
        Calculates the net credit from a dictionary of option premiums.
        """
        credit = (premiums["call_sell_3"] * 3 + premiums["put_sell_3"] * 3) - \
                 (premiums["call_buy_1"] * 1 + premiums["call_buy_2"] * 2 + \
                  premiums["put_buy_1"] * 1 + premiums["put_buy_2"] * 2)
        return credit

    def check_entry_conditions(self, net_credit, spot_price):
        """
        Checks if the entry conditions for the strategy are met.
        Using spot price as a rough proxy for capital at risk.
        """
        capital_at_risk = spot_price * 50  # A rough proxy
        if capital_at_risk == 0: return False
        return (net_credit * 50) / capital_at_risk <= self.max_credit_pct

    def calculate_mtm_pnl(self, entry_credit, current_premiums):
        """
        Calculates the Mark-to-Market (MTM) P&L of an open position.
        This is the correct way to track P&L for an open options trade.
        """
        current_credit = self.calculate_net_credit(current_premiums)
        # P&L is the difference between the credit at entry and the current debit (cost to close)
        # A positive P&L means the cost to close is less than the credit received.
        pnl = entry_credit - current_credit
        return pnl

    def calculate_pnl_at_expiry(self, spot_price_at_expiry, entry_credit):
        """
        Calculates the final profit and loss of the Batman strategy at expiry.
        """
        pnl = 0
        pnl += max(0, spot_price_at_expiry - self.strikes["call_buy_1"]) * 1
        pnl -= max(0, spot_price_at_expiry - self.strikes["call_sell_3"]) * 3
        pnl += max(0, spot_price_at_expiry - self.strikes["call_buy_2"]) * 2
        pnl += max(0, self.strikes["put_buy_1"] - spot_price_at_expiry) * 1
        pnl -= max(0, self.strikes["put_sell_3"] - spot_price_at_expiry) * 3
        pnl += max(0, self.strikes["put_buy_2"] - spot_price_at_expiry) * 2
        pnl += entry_credit
        return pnl
