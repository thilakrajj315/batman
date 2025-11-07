import time
import logging
from batman_strategy import BatmanStrategy
from finvasia_client import FinvasiaClient
from telegram_bot import TelegramBot

# Replace with your own bot token and chat ID
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

class PaperTrader:
    """
    A paper trader that simulates the Batman strategy in a live market.
    """

    def __init__(self, initial_capital=100000):
        """
        Initializes the PaperTrader.
        """
        self.strategy = BatmanStrategy()
        self.client = FinvasiaClient()
        self.bot = TelegramBot(BOT_TOKEN, CHAT_ID)
        self.capital = initial_capital
        self.open_position = None

    def run(self):
        """
        Starts the paper trading simulation.
        """
        # self.client.login()

        if not self.client.is_logged_in:
            logging.warning("Running without a logged-in Finvasia client. Using placeholder data.")

        while True:
            spot_price = self.client.get_market_data("NIFTY")["price"]

            if not self.open_position:
                strikes = self.strategy.select_strikes(spot_price)
                premiums = self.client.get_option_premiums(strikes)
                self.strategy.calculate_net_credit(premiums)
                self.strategy.calculate_capital_at_risk()

                if self.strategy.check_entry_conditions():
                    self.open_position = {
                        "strikes": strikes,
                        "entry_price": spot_price,
                        "net_credit": self.strategy.net_credit,
                        "capital_at_risk": self.strategy.capital_at_risk,
                    }
                    message = f"Opened new position: {self.open_position}"
                    logging.info(message)
                    self.bot.send_message(message)
            else:
                pnl = self.strategy.calculate_pnl_at_expiry(spot_price)
                profit_target = self.strategy.profit_target_pct * self.open_position["capital_at_risk"]
                stop_loss = -self.strategy.stop_loss_pct * self.open_position["capital_at_risk"]

                if pnl >= profit_target or pnl <= stop_loss:
                    message = f"Closing position with P&L: {pnl}"
                    logging.info(message)
                    self.bot.send_message(message)
                    self.open_position = None

            time.sleep(60)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    trader = PaperTrader()
    trader.run()
