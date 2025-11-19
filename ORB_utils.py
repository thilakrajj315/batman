from datetime import date, timedelta

def get_expiry_date_str(expiry_type="weekly"):
    today = date.today()
    if expiry_type == "weekly":
        # Weekly expiry is on Thursday
        days_to_thursday = (3 - today.weekday() + 7) % 7
        expiry_date = today + timedelta(days=days_to_thursday)
    else: # monthly
        # Find the last Thursday of the month
        year = today.year
        month = today.month
        # Start from the last day of the month
        last_day = date(year, month + 1, 1) - timedelta(days=1) if month < 12 else date(year + 1, 1, 1) - timedelta(days=1)
        # Find the last Thursday
        offset = (last_day.weekday() - 3 + 7) % 7
        expiry_date = last_day - timedelta(days=offset)

    return expiry_date.strftime('%d%b%y').upper()
