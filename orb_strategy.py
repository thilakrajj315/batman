import config

class ORBStrategy:
    def __init__(self, client):
        self.client = client
        self.morning_scan_range = config.orb['morning_scan_range']
        self.atm_strikes_range = config.orb['atm_strikes_range']
        self.expiry = config.orb['expiry']
        self.candidates = []
        self.triggers = {}

    def get_atm_strike(self, spot_price):
        return int(round(spot_price / 50.0)) * 50

    def get_strikes_to_scan(self, atm_strike):
        return [atm_strike + i * 50 for i in range(-self.atm_strikes_range, self.atm_strikes_range + 1)]

    def fetch_and_process_candles(self, spot_price):
        atm_strike = self.get_atm_strike(spot_price)
        strikes_to_scan = self.get_strikes_to_scan(atm_strike)

        candle_data = {}
        for strike in strikes_to_scan:
            # For simplicity, we'll construct the symbol name and assume NFO exchange
            # A more robust implementation would handle expiry dates and different exchanges
            ce_symbol = f"NIFTY {self.expiry.upper()} CE {strike}"
            pe_symbol = f"NIFTY {self.expiry.upper()} PE {strike}"

            ce_token = self.client.get_instrument_token('NFO', ce_symbol)
            pe_token = self.client.get_instrument_token('NFO', pe_symbol)

            if ce_token:
                candles = self.client.get_historical_data('NFO', ce_token, self.morning_scan_range)
                if candles:
                    candle_data[ce_symbol] = candles[0]

            if pe_token:
                candles = self.client.get_historical_data('NFO', pe_token, self.morning_scan_range)
                if candles:
                    candle_data[pe_symbol] = candles[0]

        self.identify_breakout_candidates(candle_data)
        return self.candidates

    def identify_breakout_candidates(self, candle_data):
        for symbol, candle in candle_data.items():
            if not all(k in candle for k in ['into', 'inth', 'intl']):
                continue

            o = float(candle.get('into'))
            h = float(candle.get('inth'))
            l = float(candle.get('intl'))

            if o == l:
                self.candidates.append({'symbol': symbol, 'type': 'bullish'})
                self.triggers[symbol] = {'buy': h}
            elif o == h:
                self.candidates.append({'symbol': symbol, 'type': 'bearish'})
                self.triggers[symbol] = {'sell': l}

    def check_trade_entry(self, live_prices):
        for symbol, trigger in self.triggers.items():
            live_price = live_prices.get(symbol)
            if not live_price:
                continue

            if 'buy' in trigger and live_price > trigger['buy']:
                return {'symbol': symbol, 'type': 'buy', 'entry_price': live_price}
            if 'sell' in trigger and live_price < trigger['sell']:
                 return {'symbol': symbol, 'type': 'sell', 'entry_price': live_price}
        return None
