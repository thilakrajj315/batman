import time
import logging
import json
import os
from datetime import datetime
import ORB_config as config
from ORB_orb_strategy import ORBStrategy
from ORB_finvasia_client import FinvasiaClient
from ORB_telegram_bot import TelegramBot, TelegramLogHandler
from ORB_pnl_tracker import PNLTracker

POSITION_FILE = "position.json"

class PaperTrader:
    def __init__(self, bot):
        self.client = FinvasiaClient()
        self.strategy = ORBStrategy(self.client)
        self.bot = bot
        self.pnl_tracker = PNLTracker(config.pnl_tracking['master_pnl_file'])
        self.capital = 100000 # Example initial capital
        self.open_position = None
        self.candidates_identified_today = False
        self.load_position()

    def load_position(self):
        if os.path.exists(POSITION_FILE):
            with open(POSITION_FILE, 'r') as f:
                self.open_position = json.load(f)
            logging.info(f"Loaded open position: {self.open_position}")

    def save_position(self):
        with open(POSITION_FILE, 'w') as f:
            json.dump(self.open_position, f, indent=4)
        logging.info(f"Saved open position to {POSITION_FILE}")

    def delete_position_file(self):
        if os.path.exists(POSITION_FILE):
            os.remove(POSITION_FILE)
            logging.info(f"Deleted {POSITION_FILE}")

    def run(self):
        self.client.login()
        if not self.client.is_logged_in:
            logging.error("Failed to log in. Exiting.")
            return

        logging.info("Login successful. Bot is running.")

        while True:
            now = datetime.now().time()

            if now.hour == 9 and now.minute >= 20 and not self.candidates_identified_today:
                nifty_token = self.client.get_instrument_token("NSE", "NIFTY 50")
                if not nifty_token:
                    logging.error("Could not find NIFTY 50 token.")
                    time.sleep(60)
                    continue

                spot_price_data = self.client.get_quotes("NSE", nifty_token)
                spot_price = spot_price_data.get('lp', 0.0)

                candidates = self.strategy.fetch_and_process_candles(spot_price)
                if candidates:
                    message = "ORB Candidates Identified:\n" + "\n".join([f"- {c['symbol']} ({c['type']})" for c in candidates])
                    logging.info(message)
                    self.candidates_identified_today = True
                else:
                    logging.info("No ORB candidates found today.")

            if not self.open_position and self.candidates_identified_today:
                symbols_to_watch = list(self.strategy.triggers.keys())
                token_symbol_map = {self.client.get_instrument_token('NFO', s): s for s in symbols_to_watch if s}
                tokens_to_watch = [token for token in token_symbol_map if token]

                live_prices_by_token = self.client.get_option_premiums('NFO', tokens_to_watch)
                live_prices_by_symbol = {token_symbol_map[token]: price for token, price in live_prices_by_token.items()}

                trade_signal = self.strategy.check_trade_entry(live_prices_by_symbol)
                if trade_signal:
                    self.open_position = trade_signal
                    self.open_position['stop_loss'] = trade_signal['entry_price'] * 0.9 if trade_signal['type'] == 'buy' else trade_signal['entry_price'] * 1.1
                    self.save_position()
                    logging.info(f"Trade Entered: {trade_signal['type'].upper()} {trade_signal['symbol']} @ {trade_signal['entry_price']}")

            if self.open_position:
                token = self.client.get_instrument_token('NFO', self.open_position['symbol'])
                if token:
                    live_price = self.client.get_option_premiums('NFO', [token]).get(token)
                    if live_price:
                        pnl = live_price - self.open_position['entry_price']
                        initial_target = abs(self.open_position['entry_price'] - self.open_position['stop_loss'])

                        if 'tsl_active' not in self.open_position and pnl >= initial_target:
                            self.open_position['tsl_active'] = True
                            self.open_position['stop_loss'] = self.open_position['entry_price']
                            logging.info(f"TSL Activated for {self.open_position['symbol']}. SL moved to breakeven.")
                            self.save_position()

                        if self.open_position.get('tsl_active'):
                            candles = self.client.get_historical_data('NFO', token, '5')
                            if candles:
                                last_candle = candles[-1]
                                if self.open_position['type'] == 'buy' and float(last_candle['intl']) > self.open_position['stop_loss']:
                                    self.open_position['stop_loss'] = float(last_candle['intl'])
                                elif self.open_position['type'] == 'sell' and float(last_candle['inth']) < self.open_position['stop_loss']:
                                    self.open_position['stop_loss'] = float(last_candle['inth'])

                        if (self.open_position['type'] == 'buy' and live_price <= self.open_position['stop_loss']) or \
                           (self.open_position['type'] == 'sell' and live_price >= self.open_position['stop_loss']):
                            exit_price = self.open_position['stop_loss']
                            self.pnl_tracker.record_trade(self.open_position['symbol'], self.open_position['entry_price'], exit_price)
                            logging.warning(f"Position Closed (TSL Hit): {self.open_position['symbol']} @ {exit_price}. PNL: {exit_price - self.open_position['entry_price']}")
                            self.open_position = None
                            self.delete_position_file()

            if now.hour == 15 and now.minute >= 30:
                if self.open_position:
                    token = self.client.get_instrument_token('NFO', self.open_position['symbol'])
                    live_price = self.client.get_option_premiums('NFO', [token]).get(token, self.open_position['entry_price'])
                    self.pnl_tracker.record_trade(self.open_position['symbol'], self.open_position['entry_price'], live_price)
                    logging.info(f"EOD Square-off: {self.open_position['symbol']}")
                    self.open_position = None
                    self.delete_position_file()

                daily_pnl = self.pnl_tracker.get_daily_pnl()
                monthly_pnl = self.pnl_tracker.get_monthly_pnl()

                summary_message = f"End of Day Report:\nDaily PNL: {daily_pnl:.2f}\nMonthly PNL: {monthly_pnl:.2f}"
                logging.info(summary_message)
                self.bot.send_file(config.pnl_tracking['master_pnl_file'], caption="Updated PNL Master File")

                self.candidates_identified_today = False
                time.sleep(3600 * 18)

            time.sleep(5)

if __name__ == "__main__":
    # 1. Initialize the bot
    bot = TelegramBot(config.telegram['bot_token'], config.telegram['chat_id'])

    # 2. Set up the root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # 3. Set up a handler to print to console
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    # 4. Set up a handler to send logs to Telegram
    telegram_handler = TelegramLogHandler(telegram_bot=bot)
    telegram_handler.setLevel(logging.WARNING) # Only send warnings and errors
    telegram_handler.setFormatter(formatter)
    logger.addHandler(telegram_handler)

    # 5. Start the trader, passing the bot instance
    try:
        trader = PaperTrader(bot=bot)
        trader.run()
    except Exception as e:
        # This will now be caught and sent to Telegram automatically
        logging.critical(f"A critical error occurred, and the bot has stopped: {e}", exc_info=True)
