import streamlit as st
import preprocessor, helper
import math
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="WhatsApp Chat Analyzer", page_icon="💬", layout="wide")

st.sidebar.title("💬 WhatsApp Chat Analyzer")
uploaded_file = st.sidebar.file_uploader("Upload your chat export (.txt)", type=["txt"])

if uploaded_file is None:
    st.title("💬 WhatsApp Chat Analyzer")
    st.markdown("Analyze your WhatsApp conversations — messages, activity patterns, response times, word clouds, and more.")
    st.divider()

    st.subheader("📤 How to export your chat from WhatsApp")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
**On Android:**
1. Open the chat you want to export
2. Tap the three dots **⋮** → **More** → **Export chat**
3. Choose **Without Media**
4. Save or share the `.txt` file
        """)
    with col2:
        st.markdown("""
**On iPhone:**
1. Open the chat you want to export
2. Tap the contact/group name at the top
3. Scroll down → **Export Chat**
4. Choose **Without Media**
5. Save or share the `.txt` file
        """)

    st.divider()
    st.subheader("📊 What you'll get")
    c1, c2, c3, c4 = st.columns(4)
    c1.info("**Top Stats**\nMessages, words, media & links shared")
    c2.info("**Timelines**\nMonthly & daily activity over time")
    c3.info("**Activity Maps**\nBusiest days, months & heatmaps")
    c4.info("**Word Analysis**\nWord cloud & most common words")

    st.divider()
    st.caption("⬅️ Upload your exported `.txt` file in the sidebar to get started.")
    st.stop()

if uploaded_file is not None:
    try:
        data = uploaded_file.getvalue().decode("utf-8")
    except UnicodeDecodeError:
        st.error("Could not read the file. Make sure it's a WhatsApp chat export (.txt) saved in UTF-8.")
        st.stop()

    try:
        df = preprocessor.preprocess(data)
    except Exception as e:
        st.error(f"This doesn't look like a valid WhatsApp chat export. Please upload a .txt file exported directly from WhatsApp (without media). Error: {e}")
        st.stop()

    if df.empty or len(df) < 2:
        st.warning("The file was parsed but contains too few messages to analyse.")
        st.stop()

    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis wrt", user_list)

    if st.sidebar.button("Show Analysis"):

        # Stats
        num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)
        st.title("Top Statistics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Messages", num_messages)
        col2.metric("Total Words", words)
        col3.metric("Media Shared", num_media_messages)
        col4.metric("Links Shared", num_links)

        # Monthly timeline (auto-aggregate if many months)
        st.title("Monthly Timeline")
        timeline = helper.monthly_timeline(selected_user, df)

        # Decide aggregation level based on number of months
        months_count = len(timeline)
        if months_count > 60:
            # Aggregate yearly
            if selected_user != 'Overall':
                df_time = df[df['user'] == selected_user]
            else:
                df_time = df
            agg = df_time.groupby(df_time['date'].dt.year).size().reset_index(name='message')
            agg.columns = ['period', 'message']
            labels = agg['period'].astype(str).tolist()
            values = agg['message'].tolist()
        elif months_count > 24:
            # Aggregate by quarter
            if selected_user != 'Overall':
                df_time = df[df['user'] == selected_user]
            else:
                df_time = df
            q = df_time.copy()
            q['quarter'] = q['date'].dt.to_period(' Q').astype(str)
            agg = q.groupby('quarter').size().reset_index(name='message')
            labels = agg['quarter'].tolist()
            values = agg['message'].tolist()
        else:
            labels = timeline['time'].tolist()
            values = timeline['message'].tolist()

        fig, ax = plt.subplots()
        ax.plot(range(len(values)), values, color='green')
        ax.set_ylabel('Messages')

        # Reduce tick labels if too many
        n = len(labels)
        max_labels = 20
        if n > max_labels:
            step = math.ceil(n / max_labels)
            positions = list(range(0, n, step))
            tick_labels = [labels[i] for i in positions]
        else:
            positions = list(range(n))
            tick_labels = labels

        ax.set_xticks(positions)
        ax.set_xticklabels(tick_labels, rotation=45, ha='right')
        ax.set_ylabel('Messages')
        plt.tight_layout()
        st.pyplot(fig)

        # Daily timeline (auto-aggregate if many days)
        st.title("Daily Timeline")
        daily_timeline = helper.daily_timeline(selected_user, df)
        days_count = len(daily_timeline)

        # Aggregate if too many days for readability
        if days_count > 365:
            # Aggregate by month
            if selected_user != 'Overall':
                df_daily = df[df['user'] == selected_user]
            else:
                df_daily = df
            d = df_daily.copy()
            d['yearmonth'] = d['date'].dt.to_period('M').astype(str)
            agg = d.groupby('yearmonth').size().reset_index(name='message')
            x_vals = range(len(agg))
            y_vals = agg['message'].tolist()
            labels_daily = agg['yearmonth'].tolist()
        elif days_count > 180:
            # Aggregate by week
            if selected_user != 'Overall':
                df_daily = df[df['user'] == selected_user]
            else:
                df_daily = df
            d = df_daily.copy()
            d['week'] = d['date'].dt.to_period('W').astype(str)
            agg = d.groupby('week').size().reset_index(name='message')
            x_vals = range(len(agg))
            y_vals = agg['message'].tolist()
            labels_daily = agg['week'].tolist()
        else:
            x_vals = range(len(daily_timeline))
            y_vals = daily_timeline['message'].tolist()
            labels_daily = daily_timeline['only_date'].astype(str).tolist()

        fig, ax = plt.subplots()
        ax.plot(x_vals, y_vals, color='black')

        # Smart x-axis labeling
        n_days = len(labels_daily)
        max_labels = 20
        if n_days > max_labels:
            step = math.ceil(n_days / max_labels)
            positions = list(range(0, n_days, step))
            tick_labels = [labels_daily[i] for i in positions]
        else:
            positions = list(range(n_days))
            tick_labels = labels_daily

        ax.set_xticks(positions)
        ax.set_xticklabels(tick_labels, rotation=45, ha='right')
        ax.set_ylabel('Messages')
        plt.tight_layout()
        st.pyplot(fig)

        # Activity map
        st.title('Activity Map')
        col1, col2 = st.columns(2)
        with col1:
            st.header("Most Busy Day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='purple')
            plt.xticks(rotation='vertical')
            ax.set_ylabel('Messages')
            st.pyplot(fig)
        with col2:
            st.header("Most Busy Month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='orange')
            plt.xticks(rotation='vertical')
            ax.set_ylabel('Messages')
            st.pyplot(fig)

        st.title("Weekly Activity Heatmap")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        fig, ax = plt.subplots()
        sns.heatmap(user_heatmap, ax=ax)
        st.pyplot(fig)

        # Most busy users (group level)
        if selected_user == 'Overall':
            st.title('Most Busy Users')
            x, new_df = helper.most_busy_users(df)
            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='blue')
                ax.set_ylabel('words')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)

        # WordCloud
        st.title("Wordcloud")
        df_wc = helper.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots()
        ax.imshow(df_wc)
        ax.axis('off')
        st.pyplot(fig)

        # Most common words
        st.title('Most Common Words')
        most_common_df = helper.most_common_words(selected_user, df)
        fig, ax = plt.subplots()
        ax.barh(most_common_df[0], most_common_df[1])
        ax.set_xlabel('Frequency')
        st.pyplot(fig)

        # Response Time Analysis
        st.title('Response Time Analysis')
        avg_df, all_gaps = helper.response_time_stats(selected_user, df)
        if avg_df.empty:
            st.info("Not enough data to compute response times.")
        else:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Avg Response Time (minutes)")
                fig, ax = plt.subplots()
                ax.barh(avg_df['user'], avg_df['avg_response_min'], color='teal')
                ax.set_xlabel('Minutes')
                st.pyplot(fig)
            with col2:
                st.subheader("Response Time Distribution")
                fig, ax = plt.subplots()
                ax.hist(all_gaps.clip(upper=120), bins=30, color='steelblue', edgecolor='white')
                ax.set_xlabel('Minutes (capped at 120)')
                ax.set_ylabel('Count')
                st.pyplot(fig)

        # GitHub-style Activity Heatmap
        st.title('Activity Heatmap')
        years = sorted(df['year'].unique().tolist())
        selected_year = st.selectbox('Select Year', ['All'] + years)
        year_filter = None if selected_year == 'All' else selected_year
        pivot = helper.github_heatmap(selected_user, df, year=year_filter)
        if pivot.empty:
            st.info("No data for selected year.")
        else:
            day_labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            fig, ax = plt.subplots(figsize=(max(12, len(pivot.columns) // 4), 3))
            sns.heatmap(
                pivot,
                ax=ax,
                cmap='Greens',
                linewidths=0.3,
                linecolor='white',
                cbar_kws={'label': 'Messages'},
                yticklabels=[day_labels[i] for i in pivot.index]
            )
            ax.set_xlabel('')
            ax.set_ylabel('')
            ax.set_xticklabels([])
            plt.tight_layout()
            st.pyplot(fig)
