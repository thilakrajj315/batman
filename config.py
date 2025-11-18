# Finvasia API Credentials
# Replace with your own credentials

username='YOUR_USERNAME'
password='YOUR_PASSWORD'
pan_or_dob='YOUR_PAN_OR_DOB' # Date of Birth format is dd-MM-yyyy
vendor_code='YOUR_VENDOR_CODE'
api_secret='YOUR_API_SECRET'
imei='YOUR_IMEI'

# ORB Strategy Parameters
orb = {
    "morning_scan_range": 5,  # in minutes (5, 15, 30, 60)
    "atm_strikes_range": 10,
    "expiry": "weekly"  # "weekly" or "monthly"
}

# Telegram Bot Credentials
telegram = {
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID"
}

# PNL Tracking Parameters
pnl_tracking = {
    "master_pnl_file": "masterpnl.xlsx"
}
