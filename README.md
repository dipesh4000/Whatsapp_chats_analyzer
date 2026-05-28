# WhatsApp Chat Analyzer

A Streamlit web app to analyze exported WhatsApp chats — works for both personal and group chats.

## Features

- **Top Statistics** — total messages, words, media shared, and links shared
- **Monthly & Daily Timelines** — visualize chat activity over time
- **Activity Map** — busiest days and months at a glance
- **Weekly Heatmap** — hour-by-hour activity across the week
- **Most Busy Users** — group-level breakdown of who talks the most
- **Word Cloud** — visual representation of most used words
- **Most Common Words** — bar chart of top 20 words (stop words filtered)

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## How to Export a WhatsApp Chat

1. Open any chat in WhatsApp
2. Tap the three dots (⋮) → More → Export chat
3. Choose **Without Media**
4. Save the `.txt` file and upload it in the app

## Supported Export Formats

- 24-hour format: `20/11/25, 22:37 - Name: Message`
- 12-hour format: `1/1/25, 10:30 am - Name: Message`

## Project Structure

```
chat_analyzer/
├── app.py              # Streamlit UI
├── preprocessor.py     # Chat parsing and date extraction
├── helper.py           # All analysis functions
├── stop_hinglish.txt   # Stop words list (English + Hinglish)
└── requirements.txt
```

## Notes

- The stop words file (`stop_hinglish.txt`) filters out common English and Hinglish filler words from word clouds and frequency charts.
- Group notification messages are automatically excluded from all analysis.
- Media messages (`<Media omitted>`) are counted separately and excluded from word analysis.
