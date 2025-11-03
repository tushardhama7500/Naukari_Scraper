import datetime
from datetime import date
import secrets  # more secure than random

def Stamp():
    """Generates a unique timestamp string including date, time, and a secure random ID."""
    # Generate a secure 10-digit random number
    event_number = secrets.randbelow(9000000000) + 1000000000
    event_date = date.today()
    now = datetime.datetime.now()
    event_time = now.strftime("%H:%M:%S.%f")[:-3] # Include milliseconds
    # Format: YYYY-MM-DD HH:MM:SS.mmm Unique Id: 10_digit_number
    ret_val = f"{event_date} {event_time}  Unique Id: {event_number}"
    return ret_val
