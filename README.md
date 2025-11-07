# Batman Options Trading Strategy

This repository contains a Python implementation of the "Batman" options trading strategy, as described in the YouTube video by The Trading Scholar. This is a zero-adjustment monthly options strategy for the Nifty index, with support for paper trading via the Finvasia API and real-time notifications through Telegram.

## Strategy Overview

The Batman strategy is a neutral, multi-leg options strategy designed for range-bound markets. It aims for a modest monthly return of around 2% with a strict stop loss of 2.5%. The key features of this strategy are:

- **Zero Adjustments:** The strategy is designed to be held without any adjustments until expiry, profit target, or stop loss is hit.
- **Monthly Expiry:** The strategy is traded on monthly Nifty options.
- **Specific Entry Time:** Trades are initiated on the Friday before the monthly expiry.
- **Defined Risk:** The strategy has a defined risk profile, with a payoff graph that resembles a "Batman" cowl.
- **Credit-Based Entry:** The strategy is only entered if the net credit received is not more than 6% of the capital.

## How to Use

### 1. Installation

Clone the repository and install the necessary Python libraries:

```bash
git clone <repository-url>
cd <repository-directory>
pip install -r requirements.txt
```

### 2. Running the Backtest

The `backtest.py` script simulates the performance of the Batman strategy using placeholder historical data. To run the backtest, execute the following command:

```bash
python backtest.py
```

### 3. Paper Trading with Finvasia and Telegram

The `paper_trader.py` script allows you to simulate the Batman strategy in a live market using the Finvasia API for market data and a Telegram bot for notifications.

#### a. Configure Finvasia API Credentials

Open the `config.py` file and replace the placeholder credentials with your own Finvasia API credentials:

```python
# Finvasia API Credentials
username='YOUR_USERNAME'
password='YOUR_PASSWORD'
pan_or_dob='YOUR_PAN_OR_DOB'
```

#### b. Configure the Telegram Bot

Open the `paper_trader.py` file and replace the placeholder bot token and chat ID with your own:

```python
# Replace with your own bot token and chat ID
BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"
```

You can get a bot token by talking to the BotFather on Telegram. You can get your chat ID by talking to the `@userinfobot` on Telegram.

#### c. Run the Paper Trader

Once you have configured your credentials, you can run the paper trader with the following command:

```bash
python paper_trader.py
```

The paper trader will fetch live market data from the Finvasia API, simulate the Batman strategy, and send you real-time notifications through your Telegram bot.

#### d. Managing Overnight Positions

The script is designed to manage positions overnight and across multiple sessions. It does this by saving the details of any open position to a `position.json` file. When you start the script, it will automatically load the position from this file and continue monitoring it.

**Important:** Do not manually delete the `position.json` file while a trade is active, as this will cause the script to lose track of your open position. The script will automatically delete the file once the position is closed.

## Disclaimer

This is not financial advice. The information provided in this repository is for educational purposes only. Trading in options involves a high level of risk and may not be suitable for all investors. Before trading, you should carefully consider your investment objectives, level of experience, and risk appetite.
