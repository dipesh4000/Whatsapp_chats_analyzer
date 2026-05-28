import re
import pandas as pd

def preprocess(data):
    data = data.replace('\u2068', '').replace('\u2069', '')  # strip WhatsApp unicode isolates
    # Supports both 24hr format: 20/11/25, 22:37 - and 12hr: 1/1/25, 10:30 am -
    pattern_24hr = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'
    pattern_12hr = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s[aApP][mM]\s-\s'

    if re.search(pattern_12hr, data):
        pattern = pattern_12hr
        date_format = '%d/%m/%y, %I:%M %p'
    else:
        pattern = pattern_24hr
        date_format = '%d/%m/%y, %H:%M'

    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    df = pd.DataFrame({'user_message': messages, 'date': dates})
    df['date'] = df['date'].str.replace(' - ', '', regex=False).pipe(pd.to_datetime, format=date_format)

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
