import logging
import ORB_config as config
from shoonyapy.shoonyapy import ShoonyaApi
from datetime import datetime

class FinvasiaClient:
    def __init__(self):
        self.api = None
        self.is_logged_in = False
        try:
            # The constructor for ShoonyaApi handles the login process directly.
            self.api = ShoonyaApi(
                username=config.username,
                password=config.password,
                pan_or_dob=config.pan_or_dob,
                vendor_code=config.vendor_code,
                api_key=config.api_secret,  # The library uses 'api_key'
                imei=config.imei
            )
            # If the constructor succeeds without an exception, we assume login is successful.
            self.is_logged_in = True
            logging.info("Successfully initialized and logged in to Finvasia API.")
        except Exception as e:
            logging.error(f"An error occurred during Finvasia API initialization: {e}", exc_info=True)

    def get_instrument_token(self, exchange, symbol):
        if not self.is_logged_in:
            logging.warning("Not logged in. Cannot get instrument token.")
            return None
        try:
            ret = self.api.searchscrip(exchange=exchange, searchtext=symbol)
            if ret and ret.get('stat') == 'Ok' and ret.get('values'):
                return ret['values'][0]['token']
        except Exception as e:
            logging.error(f"Error getting instrument token for {symbol}: {e}", exc_info=True)
        return None

    def get_historical_data(self, exchange, token, interval='5'):
        if not self.is_logged_in:
            logging.warning("Not logged in. Cannot get historical data.")
            return None
        try:
            starttime = datetime.now().replace(hour=9, minute=15, second=0, microsecond=0)
            endtime = datetime.now()
            return self.api.get_time_price_series(exchange=exchange, token=token, starttime=starttime.timestamp(), endtime=endtime.timestamp(), interval=interval)
        except Exception as e:
            logging.error(f"Error getting historical data for token {token}: {e}", exc_info=True)
        return None

    def get_option_premiums(self, exchange, tokens):
        if not self.is_logged_in:
            logging.warning("Not logged in. Cannot get option premiums.")
            return {}
        premiums = {}
        for token in tokens:
            try:
                ret = self.api.get_quotes(exchange=exchange, token=token)
                if ret and ret.get('stat') == 'Ok':
                    premiums[token] = float(ret.get('lp', 0.0))
            except Exception as e:
                logging.error(f"Error getting option premium for token {token}: {e}", exc_info=True)
        return premiums
