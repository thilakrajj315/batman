import pandas as pd
import numpy as np
from batman_strategy import BatmanStrategy

def load_historical_data():
    """
    Loads historical options data for backtesting.
    """
    dates = pd.to_datetime(pd.date_range(start="2023-01-01", end="2023-12-31", freq="D"))
    spot_prices = 17500 + np.random.randn(len(dates)).cumsum() * 10

    # Placeholder for option premiums
    premiums = {
        "call_buy_1": 100 + np.random.randn(len(dates)).cumsum(),
        "call_sell_3": 150 + np.random.randn(len(dates)).cumsum(),
        "call_buy_2": 50 + np.random.randn(len(dates)).cumsum(),
        "put_buy_1": 100 + np.random.randn(len(dates)).cumsum(),
        "put_sell_3": 150 + np.random.randn(len(dates)).cumsum(),
        "put_buy_2": 50 + np.random.randn(len(dates)).cumsum(),
    }

    data = pd.DataFrame({"date": dates, "spot_price": spot_prices, **premiums})
    return data

def run_backtest(strategy, data):
    """
    Runs a backtest of the Batman strategy on the given historical data.
    """
    results = {
        "trades": [],
        "total_profit_loss": 0,
        "wins": 0,
        "losses": 0,
    }

    for i in range(0, len(data), 30):  # Simulate monthly trades
        entry_date = data["date"].iloc[i]
        spot_price = data["spot_price"].iloc[i]

        premiums = {key: data[key].iloc[i] for key in data.columns if key not in ["date", "spot_price"]}

        strikes = strategy.select_strikes(spot_price)
        strategy.calculate_net_credit(premiums)
        strategy.calculate_capital_at_risk()

        if strategy.check_entry_conditions():
            expiry_index = min(i + 15, len(data) - 1)
            spot_price_at_expiry = data["spot_price"].iloc[expiry_index]

            pnl = strategy.calculate_pnl_at_expiry(spot_price_at_expiry)

            results["trades"].append({"entry_date": entry_date, "pnl": pnl})
            results["total_profit_loss"] += pnl
            if pnl > 0:
                results["wins"] += 1
            else:
                results["losses"] += 1

    return results

if __name__ == "__main__":
    strategy = BatmanStrategy()
    data = load_historical_data()
    results = run_backtest(strategy, data)

    print("Backtest Results:")
    print(f"Total Trades: {len(results['trades'])}")
    print(f"Wins: {results['wins']}")
    print(f"Losses: {results['losses']}")
    print(f"Total Profit/Loss: {results['total_profit_loss']:.2f}")
