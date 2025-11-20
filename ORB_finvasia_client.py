import logging
import ORB_config as config
from NorenRestApiPy.NorenApi import NorenApi
import pyotp
from datetime import datetime

class FinvasiaClient:
    def __init__(self):
        self.api = NorenApi(
            host=config.host,
            websocket=config.websocket,
            eodhost=config.eodhost
        )
        self.is_logged_in = False

    def login(self):
        try:
            totp = pyotp.TOTP(config.pan_or_dob).now()
            ret = self.api.login(
                userid=config.username,
                password=config.password,
                twoFA=totp,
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

    def get_instrument_token(self, exchange, symbol):
        ret = self.api.searchscrip(exchange=exchange, searchtext=symbol)
        if ret and ret.get('stat') == 'Ok' and ret.get('values'):
            return ret['values'][0]['token']
        return None

    def get_historical_data(self, exchange, token, interval='5'):
        starttime = datetime.now().replace(hour=9, minute=15, second=0, microsecond=0)
        endtime = datetime.now()
        ret = self.api.get_time_price_series(exchange=exchange, token=token, starttime=starttime.timestamp(), endtime=endtime.timestamp(), interval=interval)
        return ret

    def get_option_premiums(self, exchange, tokens):
        premiums = {}
        for token in tokens:
            ret = self.api.get_quotes(exchange=exchange, token=token)
            if ret and ret.get('stat') == 'Ok':
                premiums[token] = float(ret.get('lp', 0.0))
        return premiums
