import re
import pandas as pd
from dateutil import parser as _dateutil_parser

def preprocess(data):
    data = data.replace('\u2068', '').replace('\u2069', '')  # strip WhatsApp unicode isolates
    # Supports both 24hr format: 20/11/25, 22:37 - and 12hr: 1/1/25, 10:30 am -
    pattern_24hr = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'
    pattern_12hr = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s[aApP][mM]\s-\s'

    if re.search(pattern_12hr, data):
        pattern = pattern_12hr
        possible_formats = ['%d/%m/%y, %I:%M %p', '%d/%m/%Y, %I:%M %p']
    else:
        pattern = pattern_24hr
        possible_formats = ['%d/%m/%y, %H:%M', '%d/%m/%Y, %H:%M']

    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    df = pd.DataFrame({'user_message': messages, 'date': dates})
    df['date'] = df['date'].str.replace(' - ', '', regex=False)

    # Try parsing with common known formats first (handles 2-digit and 4-digit years).
    parsed_dates = None
    for fmt in possible_formats:
        try:
            parsed_dates = pd.to_datetime(df['date'], format=fmt)
            break
        except Exception:
            parsed_dates = None

    # Fallback to pandas' parser (more flexible) if strict formats failed.
    if parsed_dates is None:
        # Fallback: use dateutil parser per-element to avoid pandas' format-inference warning
        try:
            parsed_dates = df['date'].apply(lambda x: _dateutil_parser.parse(x, dayfirst=True))
        except Exception:
            parsed_dates = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')

        if parsed_dates.isna().any():
            sample = df['date'].iloc[0] if not df['date'].empty else 'N/A'
            raise ValueError(f"Failed to parse message timestamps. Sample timestamp: {sample}")

    df['date'] = parsed_dates

    df[['user', 'message']] = df['user_message'].str.split(':', n=1, expand=True)
    df = df[df['message'].notna()]
    df.drop(columns=['user_message'], inplace=True)

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df['hour']:
        if hour == 23:
            period.append("23-00")
        else:
            period.append(f"{hour}-{hour + 1}")
    df['period'] = period

    return df
