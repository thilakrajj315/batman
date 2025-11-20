import ORB_credentials as creds

# Finvasia API Credentials
host = creds.ORB_HOST
websocket = creds.ORB_WEBSOCKET
eodhost = creds.ORB_EODHOST
username = creds.ORB_USER_ID
password = creds.ORB_PASSWORD
pan_or_dob = creds.ORB_TOTP_SECRET
vendor_code = creds.ORB_VENDOR_CODE
api_secret = creds.ORB_API_KEY
imei = creds.ORB_IMEI

# ORB Strategy Parameters
orb = {
    "morning_scan_range": 5,
    "atm_strikes_range": 10,
    "expiry": "weekly"
}

# Telegram Bot Credentials
telegram = {
    "bot_token": creds.TELEGRAM_CONFIG["token"],
    "chat_id": creds.TELEGRAM_CONFIG["chat_id"]
}

# PNL Tracking Parameters
pnl_tracking = {
    "master_pnl_file": "masterpnl.xlsx"
}
