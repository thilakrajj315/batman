import pandas as pd
import numpy as np
from batman_strategy import BatmanStrategy

def generate_historical_data(days=365):
    """
    Generates more realistic, correlated historical data for backtesting.
    """
    dates = pd.to_datetime(pd.date_range(start="2023-01-01", periods=days, freq="D"))
    spot_prices = 17500 + (np.random.randn(days) * 15).cumsum()

    data = pd.DataFrame({"date": dates, "spot_price": spot_prices})

    # Simulate option premiums that react to the spot price
    strategy = BatmanStrategy()
    all_premiums = []
    for spot in data['spot_price']:
        strikes = strategy.select_strikes(spot)
        premiums = {}
        for key, strike_price in strikes.items():
            base_premium = 50
            if 'call' in key:
                intrinsic = max(0, spot - strike_price)
                extrinsic = base_premium * np.exp(-0.01 * abs(spot - strike_price))
            else: # put
                intrinsic = max(0, strike_price - spot)
                extrinsic = base_premium * np.exp(-0.01 * abs(spot - strike_price))
            premiums[key] = intrinsic + extrinsic
        all_premiums.append(premiums)

    premium_df = pd.DataFrame(all_premiums)
    data = pd.concat([data, premium_df], axis=1)
    return data

def run_backtest(strategy, data):
    """
    Runs a backtest of the Batman strategy on the generated historical data.
    """
    results = {
        "trades": [],
        "total_profit_loss": 0,
        "wins": 0,
        "losses": 0,
    }

    open_position = None

    for i in range(len(data) - 1): # Iterate through each day
        spot_price = data["spot_price"].iloc[i]
        premiums = data.drop(columns=['date', 'spot_price']).iloc[i].to_dict()

        if not open_position:
            strikes = strategy.select_strikes(spot_price)
            net_credit = strategy.calculate_net_credit(premiums)

            if strategy.check_entry_conditions(net_credit, spot_price):
                open_position = {
                    "entry_date": data["date"].iloc[i],
                    "entry_credit": net_credit,
                    "strikes": strikes
                }
        else:
            # Monitor open position
            pnl = strategy.calculate_mtm_pnl(open_position['entry_credit'], premiums)

            profit_target = strategy.profit_target_pct * open_position['entry_credit']
            stop_loss = -strategy.stop_loss_pct * open_position['entry_credit']

            # Exit if target/stop is hit, or after 15 days
            days_in_trade = (data["date"].iloc[i] - open_position['entry_date']).days
            if pnl >= profit_target or pnl <= stop_loss or days_in_trade >= 15:
                final_pnl = pnl
                results["trades"].append({"entry_date": open_position['entry_date'], "pnl": final_pnl})
                results["total_profit_loss"] += final_pnl
                if final_pnl > 0:
                    results["wins"] += 1
                else:
                    results["losses"] += 1
                open_position = None

    return results

if __name__ == "__main__":
    strategy = BatmanStrategy()
    data = generate_historical_data()
    results = run_backtest(strategy, data)

    print("Backtest Results:")
    if results["trades"]:
        print(f"Total Trades: {len(results['trades'])}")
        print(f"Wins: {results['wins']}")
        print(f"Losses: {results['losses']}")
        print(f"Total Profit/Loss: {results['total_profit_loss']:.2f}")
    else:
        print("No trades were executed.")
