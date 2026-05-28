from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import os

extract = URLExtract()

MEDIA_MSG = '<Media omitted>'

def _load_stop_words():
    path = os.path.join(os.path.dirname(__file__), 'stop_hinglish.txt')
    with open(path, 'r') as f:
        return set(f.read().splitlines())

def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(message.split())

    num_media_messages = df[df['message'].str.strip() == MEDIA_MSG].shape[0]

    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages, len(words), num_media_messages, len(links)

def most_busy_users(df):
    x = df['user'].value_counts().head()
    counts = df['user'].value_counts().reset_index()
    counts.columns = ['name', 'count']
    counts['percent'] = round((counts['count'] / df.shape[0]) * 100, 2)
    return x, counts[['name', 'percent']]

def create_wordcloud(selected_user, df):
    stop_words = _load_stop_words()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'].str.strip() != MEDIA_MSG].copy()

    def remove_stop_words(message):
        return " ".join(w for w in message.lower().split() if w not in stop_words)

    temp['message'] = temp['message'].apply(remove_stop_words)
    wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
    return wc.generate(temp['message'].str.cat(sep=" "))

def most_common_words(selected_user, df):
    stop_words = _load_stop_words()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'].str.strip() != MEDIA_MSG]

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)

    return pd.DataFrame(Counter(words).most_common(20))

def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline['month'] + "-" + timeline['year'].astype(str)
    return timeline

def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df.groupby('only_date').count()['message'].reset_index()

def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()

def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()

def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

def response_time_stats(selected_user, df):
    """Returns a df of avg response times per user and a series of all response gaps for histogram."""
    temp = df[df['user'] != 'group_notification'].copy()
    temp = temp[temp['message'].str.strip() != MEDIA_MSG].reset_index(drop=True)

    gaps = []
    for i in range(1, len(temp)):
        prev_user = temp.loc[i - 1, 'user']
        curr_user = temp.loc[i, 'user']
        if curr_user != prev_user:  # only count cross-user replies
            delta = (temp.loc[i, 'date'] - temp.loc[i - 1, 'date']).total_seconds() / 60  # minutes
            if 0 < delta < 1440:  # ignore gaps > 24hrs (not a reply)
                gaps.append({'user': curr_user, 'response_time_min': delta})

    gaps_df = pd.DataFrame(gaps)
    if gaps_df.empty:
        return pd.DataFrame(), pd.Series(dtype=float)

    if selected_user != 'Overall':
        gaps_df = gaps_df[gaps_df['user'] == selected_user]

    avg_df = (
        gaps_df.groupby('user')['response_time_min']
        .mean()
        .round(1)
        .reset_index()
        .rename(columns={'response_time_min': 'avg_response_min'})
        .sort_values('avg_response_min')
    )
    return avg_df, gaps_df['response_time_min']

def github_heatmap(selected_user, df, year=None):
    """Returns a (7 x num_weeks) pivot for a GitHub-style activity heatmap."""
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    if year:
        df = df[df['year'] == year]

    daily = df.groupby('only_date').size().reset_index(name='count')
    daily['only_date'] = pd.to_datetime(daily['only_date'])
    daily['week'] = daily['only_date'].dt.isocalendar().week.astype(int)
    daily['year_week'] = daily['only_date'].dt.strftime('%Y-W%V')
    daily['dow'] = daily['only_date'].dt.dayofweek  # 0=Mon, 6=Sun

    pivot = daily.pivot_table(index='dow', columns='year_week', values='count', aggfunc='sum').fillna(0)
    return pivot
