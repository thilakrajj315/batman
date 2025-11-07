import logging
from shoonya_client import ShoonyaApi
import config

class FinvasiaClient:
    """
    A client for interacting with the Finvasia Shoonya API.
    """

    def __init__(self):
        """
        Initializes the FinvasiaClient.
        """
        self.api = ShoonyaApi()
        self.is_logged_in = False

    def login(self):
        """
        Logs in to the Finvasia Shoonya API.
        """
        try:
            ret = self.api.login(
                username=config.username,
                password=config.password,
                twoFA=config.pan_or_dob,
                vendor_code=config.vendor_code,
                api_secret=config.api_secret,
                imei=config.imei
            )

            if ret is not None and ret['stat'] == 'Ok':
                self.is_logged_in = True
                logging.info("Successfully logged in to Finvasia API.")
            else:
                logging.error("Failed to log in to Finvasia API.")
        except Exception as e:
            logging.error(f"An error occurred during login: {e}")

    def get_market_data(self, symbol):
        """
        Fetches real-time market data for a given symbol.
        """
        if not self.is_logged_in:
            logging.error("You must be logged in to fetch market data.")
            return None

        # Placeholder for real market data fetching logic
        logging.info(f"Fetching market data for {symbol}...")
        return {"symbol": symbol, "price": 17500 + 100 * (0.5 - logging.getLogger().getEffectiveLevel() / 100)}


    def get_option_premiums(self, strikes):
        """
        Fetches the premiums for the given option strikes.
        """
        if not self.is_logged_in:
            logging.error("You must be logged in to fetch option premiums.")
            return None

        # Placeholder for real option premium fetching logic
        logging.info("Fetching option premiums...")
        premiums = {
            "call_buy_1": 100,
            "call_sell_3": 150,
            "call_buy_2": 50,
            "put_buy_1": 100,
            "put_sell_3": 150,
            "put_buy_2": 50,
        }
        return premiums

    def place_paper_trade(self, order):
        """
        Simulates placing a paper trade.
        """
        if not self.is_logged_in:
            logging.error("You must be logged in to place a paper trade.")
            return None

        logging.info(f"Placing paper trade: {order}")
        return {"status": "success", "order_id": "paper_trade_123"}

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    client = FinvasiaClient()
    # client.login()

    if client.is_logged_in:
        market_data = client.get_market_data("NIFTY")
        print(f"Market data: {market_data}")

        order = {
            "symbol": "NIFTY23DECFUT",
            "type": "BUY",
            "quantity": 1,
        }
        trade_result = client.place_paper_trade(order)
        print(f"Trade result: {trade_result}")
