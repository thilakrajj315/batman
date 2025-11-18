import pandas as pd
import os
from datetime import datetime

class PNLTracker:
    def __init__(self, master_file):
        self.master_file = master_file
        self.columns = ['Date', 'Symbol', 'EntryPrice', 'ExitPrice', 'PNL']
        self.df = self.load_pnl_sheet()

    def load_pnl_sheet(self):
        if os.path.exists(self.master_file):
            return pd.read_excel(self.master_file)
        else:
            return pd.DataFrame(columns=self.columns)

    def record_trade(self, symbol, entry_price, exit_price):
        pnl = exit_price - entry_price
        trade_data = {
            'Date': datetime.now().strftime('%Y-%m-%d'),
            'Symbol': symbol,
            'EntryPrice': entry_price,
            'ExitPrice': exit_price,
            'PNL': pnl
        }
        new_row = pd.DataFrame([trade_data])
        self.df = pd.concat([self.df, new_row], ignore_index=True)
        self.save_pnl_sheet()

    def get_daily_pnl(self):
        today = datetime.now().strftime('%Y-%m-%d')
        daily_trades = self.df[self.df['Date'] == today]
        return daily_trades['PNL'].sum()

    def get_monthly_pnl(self):
        self.df['Month'] = pd.to_datetime(self.df['Date']).dt.to_period('M')
        current_month = pd.Period(datetime.now(), 'M')
        monthly_trades = self.df[self.df['Month'] == current_month]
        return monthly_trades['PNL'].sum()

    def save_pnl_sheet(self):
        self.df.to_excel(self.master_file, index=False)
