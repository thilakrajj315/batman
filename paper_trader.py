import time
import logging
import json
import os
from batman_strategy import BatmanStrategy
from finvasia_client import FinvasiaClient
from telegram_bot import TelegramBot

# Replace with your own bot token and chat ID
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"
POSITION_FILE = "position.json"

class PaperTrader:
    """
    A paper trader that simulates the Batman strategy in a live market.
    """

    def __init__(self, initial_capital=100000):
        self.strategy = BatmanStrategy()
        self.client = FinvasiaClient()
        self.bot = TelegramBot(BOT_TOKEN, CHAT_ID)
        self.capital = initial_capital
        self.open_position = None
        self.load_position()

    def load_position(self):
        """Loads an open position from the position file, if it exists."""
        if os.path.exists(POSITION_FILE):
            with open(POSITION_FILE, 'r') as f:
                self.open_position = json.load(f)
            logging.info(f"Loaded open position: {self.open_position}")
            self.client.set_strikes(self.open_position['strikes'])

    def save_position(self):
        """Saves the current open position to the position file."""
        with open(POSITION_FILE, 'w') as f:
            json.dump(self.open_position, f, indent=4)
        logging.info(f"Saved open position to {POSITION_FILE}")

    def delete_position_file(self):
        """Deletes the position file."""
        if os.path.exists(POSITION_FILE):
            os.remove(POSITION_FILE)
            logging.info(f"Deleted {POSITION_FILE}")

    def run(self):
        """
        Starts the paper trading simulation.
        """
        # self.client.login() # Uncomment when using real credentials
        if not self.client.is_logged_in:
            logging.warning("Running without a logged-in Finvasia client. Using simulated data.")

        while True:
            market_data = self.client.get_market_data("NIFTY")
            spot_price = market_data["price"]

            if not self.open_position:
                strikes = self.strategy.select_strikes(spot_price)
                self.client.set_strikes(strikes)
                premiums = self.client.get_option_premiums()

                if not premiums:
                    time.sleep(5)
                    continue

                net_credit = self.strategy.calculate_net_credit(premiums)

                if self.strategy.check_entry_conditions(net_credit, spot_price):
                    self.open_position = {
                        "strikes": strikes,
                        "entry_credit": net_credit,
                    }
                    message = f"Opened new position @ Nifty {spot_price:.2f}. Strikes: {strikes}. Entry Credit: {net_credit:.2f}"
                    logging.info(message)
                    self.bot.send_message(message)
                    self.save_position()
            else:
                current_premiums = self.client.get_option_premiums()
                if not current_premiums:
                    time.sleep(5)
                    continue

                pnl = self.strategy.calculate_mtm_pnl(self.open_position['entry_credit'], current_premiums)

                profit_target = self.strategy.profit_target_pct * self.open_position['entry_credit']
                stop_loss = -self.strategy.stop_loss_pct * self.open_position['entry_credit']

                logging.info(f"Monitoring P&L: {pnl:.2f} | Target: {profit_target:.2f} | Stop: {stop_loss:.2f}")

                if pnl >= profit_target or pnl <= stop_loss:
                    message = f"Closing position! Nifty @ {spot_price:.2f}. Final P&L: {pnl:.2f}"
                    logging.info(message)
                    self.bot.send_message(message)
                    self.open_position = None
                    self.delete_position_file()

            time.sleep(5) # Check every 5 seconds

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    trader = PaperTrader()
    trader.run()
