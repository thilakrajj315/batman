import logging
import time
import random
import config
from shoonya_client import ShoonyaApi

class FinvasiaClient:
    """
    A client for interacting with the Finvasia Shoonya API.
    This version uses simulated data for testing purposes.
    """

    def __init__(self):
        self.api = ShoonyaApi()
        self.is_logged_in = False
        self.spot_price = 17500
        self.last_spot_update = time.time()
        self.strikes = {}

    def login(self):
        """Logs in to the Finvasia Shoonya API using credentials from config."""
        try:
            ret = self.api.login(
                username=config.username,
                password=config.password,
                twoFA=config.pan_or_dob,
                vendor_code=config.vendor_code,
                api_secret=config.api_secret,
                imei=config.imei
            )
            if ret and ret.get('stat') == 'Ok':
                self.is_logged_in = True
                logging.info("Successfully logged in to Finvasia API.")
            else:
                logging.error(f"Failed to log in to Finvasia API: {ret}")
        except Exception as e:
            logging.error(f"An error occurred during login: {e}", exc_info=True)

    def get_market_data(self, symbol):
        """
        Simulates fetching real-time market data for a symbol.
        The spot price will fluctuate randomly.
        """
        current_time = time.time()
        if current_time - self.last_spot_update > 1:  # Update price every second
            self.spot_price += random.uniform(-5, 5)
            self.last_spot_update = current_time
        return {"symbol": symbol, "price": self.spot_price}

    def set_strikes(self, strikes):
        """Sets the strikes for which to simulate premium data."""
        self.strikes = strikes

    def get_option_premiums(self):
        """
        Simulates fetching premiums for the stored option strikes.
        Premiums will react logically to changes in the spot price.
        """
        if not self.strikes:
            return {}

        premiums = {}
        for key, strike_price in self.strikes.items():
            base_premium = 100  # A base value
            if 'call' in key:
                # Intrinsic value for calls
                intrinsic = max(0, self.spot_price - strike_price)
                # A simple formula for extrinsic value (time + volatility)
                extrinsic = base_premium * (1 - abs(self.spot_price - strike_price) / self.spot_price)
            elif 'put' in key:
                # Intrinsic value for puts
                intrinsic = max(0, strike_price - self.spot_price)
                # A simple formula for extrinsic value
                extrinsic = base_premium * (1 - abs(self.spot_price - strike_price) / self.spot_price)

            simulated_premium = intrinsic + max(10, extrinsic) # Ensure premium is not zero
            premiums[key] = round(simulated_premium, 2)

        return premiums
