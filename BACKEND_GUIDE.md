# Backend Implementation Guide — WhatsApp Chat Analyzer

## Project Structure

```
chat_analyzer/
├── backend/
│   ├── main.py               # FastAPI app, all routes
│   ├── preprocessor.py       # copy as-is from current project
│   ├── helper.py             # copy as-is from current project
│   ├── stop_hinglish.txt     # copy as-is
│   └── requirements.txt
├── frontend/                 # your React app
└── streamlit_app/            # keep the old streamlit version, don't delete it
    ├── app.py
    └── ...
```

---

## Setup

```bash
mkdir backend && cd backend
pip install fastapi uvicorn python-multipart pandas wordcloud urlextract
```

requirements.txt for backend only:
```
fastapi
uvicorn
python-multipart
pandas
wordcloud
urlextract
Pillow
```

---

## main.py — Full API Design

### Boilerplate

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import preprocessor, helper
import io, base64
from wordcloud import WordCloud

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # your React dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
```

CORS is mandatory — without it your React frontend will get blocked by the browser when calling the API.
Change `allow_origins` to your deployed frontend URL before deploying.

---

### How to handle the uploaded file across requests

The problem: user uploads a file once, then clicks different analysis sections.
You don't want to re-upload the file on every request.

**Solution — store the parsed dataframe in a server-side session using a simple dict keyed by a session token.**

```python
import uuid

sessions = {}  # { session_id: df }
```

This is fine for a portfolio project. For production you'd use Redis, but don't overcomplicate it.

---

### Endpoint 1 — Upload and parse

```
POST /upload
Content-Type: multipart/form-data
Body: file (the .txt chat export)

Response:
{
  "session_id": "abc-123",
  "users": ["Overall", "Dipesh", "Aneesh Khandelwal", ...]
}
```

```python
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.endswith(".txt"):
        raise HTTPException(400, "Only .txt files are supported.")
    
    try:
        content = await file.read()
        data = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "File is not valid UTF-8.")
    
    try:
        df = preprocessor.preprocess(data)
    except Exception:
        raise HTTPException(400, "Not a valid WhatsApp chat export.")
    
    if df.empty or len(df) < 2:
        raise HTTPException(400, "File parsed but contains too few messages.")
    
    session_id = str(uuid.uuid4())
    sessions[session_id] = df
    
    user_list = [u for u in df['user'].unique() if u != 'group_notification']
    user_list.sort()
    user_list.insert(0, "Overall")
    
    return {"session_id": session_id, "users": user_list}
```

The frontend stores `session_id` in state and sends it as a query param on every subsequent request.

---

### Helper — get df from session

```python
def get_df(session_id: str):
    df = sessions.get(session_id)
    if df is None:
        raise HTTPException(404, "Session not found. Please re-upload your file.")
    return df
```

---

### Endpoint 2 — Stats

```
GET /stats?session_id=abc-123&user=Overall

Response:
{
  "num_messages": 1200,
  "num_words": 8400,
  "num_media": 340,
  "num_links": 56
}
```

```python
@app.get("/stats")
def stats(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    num_messages, words, num_media, num_links = helper.fetch_stats(user, df)
    return {
        "num_messages": num_messages,
        "num_words": words,
        "num_media": num_media,
        "num_links": num_links
    }
```

---

### Endpoint 3 — Monthly Timeline

```
GET /timeline/monthly?session_id=abc-123&user=Overall

Response:
{
  "labels": ["January-2025", "February-2025", ...],
  "values": [120, 340, ...]
}
```

```python
@app.get("/timeline/monthly")
def monthly_timeline(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    timeline = helper.monthly_timeline(user, df)
    return {
        "labels": timeline['time'].tolist(),
        "values": timeline['message'].tolist()
    }
```

---

### Endpoint 4 — Daily Timeline

```
GET /timeline/daily?session_id=abc-123&user=Overall

Response:
{
  "labels": ["2025-01-01", "2025-01-02", ...],
  "values": [12, 5, ...]
}
```

```python
@app.get("/timeline/daily")
def daily_timeline(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    daily = helper.daily_timeline(user, df)
    return {
        "labels": daily['only_date'].astype(str).tolist(),
        "values": daily['message'].tolist()
    }
```

---

### Endpoint 5 — Activity Map (busy day + busy month)

```
GET /activity/map?session_id=abc-123&user=Overall

Response:
{
  "busy_day":   { "labels": ["Monday", ...], "values": [200, ...] },
  "busy_month": { "labels": ["January", ...], "values": [400, ...] }
}
```

```python
@app.get("/activity/map")
def activity_map(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    busy_day = helper.week_activity_map(user, df)
    busy_month = helper.month_activity_map(user, df)
    return {
        "busy_day":   {"labels": busy_day.index.tolist(),   "values": busy_day.values.tolist()},
        "busy_month": {"labels": busy_month.index.tolist(), "values": busy_month.values.tolist()}
    }
```

---

### Endpoint 6 — Weekly Heatmap (hour x day)

```
GET /activity/heatmap?session_id=abc-123&user=Overall

Response:
{
  "days":    ["Monday", "Tuesday", ...],
  "periods": ["0-1", "1-2", ...],
  "values":  [[0, 2, 5, ...], ...]   ← 2D array, one row per day
}
```

```python
@app.get("/activity/heatmap")
def activity_heatmap(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    heatmap = helper.activity_heatmap(user, df)
    return {
        "days":    heatmap.index.tolist(),
        "periods": heatmap.columns.tolist(),
        "values":  heatmap.values.tolist()
    }
```

---

### Endpoint 7 — Most Busy Users (group only)

```
GET /users/busy?session_id=abc-123

Response:
{
  "labels":   ["Dipesh", "Aneesh", ...],
  "values":   [400, 300, ...],
  "table":    [{"name": "Dipesh", "percent": 33.2}, ...]
}
```

```python
@app.get("/users/busy")
def busy_users(session_id: str):
    df = get_df(session_id)
    x, table_df = helper.most_busy_users(df)
    return {
        "labels": x.index.tolist(),
        "values": x.values.tolist(),
        "table":  table_df.to_dict(orient="records")
    }
```

---

### Endpoint 8 — Most Common Words

```
GET /words/common?session_id=abc-123&user=Overall

Response:
{
  "words":  ["bhai", "kya", "hai", ...],
  "counts": [120, 98, 87, ...]
}
```

```python
@app.get("/words/common")
def common_words(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    words_df = helper.most_common_words(user, df)
    return {
        "words":  words_df[0].tolist(),
        "counts": words_df[1].tolist()
    }
```

---

### Endpoint 9 — Word Cloud

Word clouds can't be sent as JSON data — you generate the image on the backend and send it as a base64 string. The frontend renders it in an `<img>` tag.

```
GET /words/cloud?session_id=abc-123&user=Overall

Response:
{
  "image": "data:image/png;base64,iVBORw0KGgo..."
}
```

```python
import io, base64
from PIL import Image
import numpy as np

@app.get("/words/cloud")
def word_cloud(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    wc = helper.create_wordcloud(user, df)
    
    img = wc.to_image()           # PIL Image
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode()
    
    return {"image": f"data:image/png;base64,{encoded}"}
```

On the React side:
```jsx
<img src={data.image} alt="Word Cloud" />
```

---

### Endpoint 10 — Response Time Analysis

```
GET /response-time?session_id=abc-123&user=Overall

Response:
{
  "avg_per_user": [{"user": "Dipesh", "avg_response_min": 4.2}, ...],
  "all_gaps":     [1.2, 3.4, 0.8, ...]
}
```

```python
@app.get("/response-time")
def response_time(session_id: str, user: str = "Overall"):
    df = get_df(session_id)
    avg_df, all_gaps = helper.response_time_stats(user, df)
    if avg_df.empty:
        return {"avg_per_user": [], "all_gaps": []}
    return {
        "avg_per_user": avg_df.to_dict(orient="records"),
        "all_gaps":     all_gaps.tolist()
    }
```

---

### Endpoint 11 — GitHub Heatmap

```
GET /activity/github?session_id=abc-123&user=Overall&year=2025

Response:
{
  "weeks": ["2025-W01", "2025-W02", ...],
  "values": [[0,2,5,0,1,0,3], [1,0,0,4,...], ...]  ← one list per week, 7 values (Mon-Sun)
}
```

```python
@app.get("/activity/github")
def github_heatmap(session_id: str, user: str = "Overall", year: int = None):
    df = get_df(session_id)
    pivot = helper.github_heatmap(user, df, year=year)
    if pivot.empty:
        return {"weeks": [], "values": []}
    return {
        "weeks":  pivot.columns.tolist(),
        "values": pivot.values.tolist()   # shape: (7, num_weeks)
    }
```

---

## Running locally

```bash
cd backend
uvicorn main:app --reload --port 8000
```

API docs auto-generated at: `http://localhost:8000/docs`
Test every endpoint there before touching the frontend.

---

## Deployment

**Backend → Render (free tier)**
1. Push `backend/` folder to GitHub
2. Go to render.com → New Web Service → connect repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Done. You get a URL like `https://your-app.onrender.com`

**Frontend → Vercel**
1. Push `frontend/` to GitHub
2. Import on vercel.com, it auto-detects React/Vite
3. Set env variable: `VITE_API_URL=https://your-app.onrender.com`
4. In your React code use `import.meta.env.VITE_API_URL` as the base URL for all fetch calls

**Update CORS before deploying:**
```python
allow_origins=["https://your-frontend.vercel.app"]
```

---

## One thing to keep in mind

The `sessions = {}` dict lives in memory. On Render's free tier the server spins down after inactivity and restarts cold — all sessions are lost. This means if a user uploads a file, waits 15 minutes, then clicks a chart, they'll get a 404.

Handle this gracefully on the frontend — if any request returns 404, show a message like *"Session expired, please re-upload your file"* and clear the session_id from state.

For a portfolio project this is completely acceptable. Don't add Redis just to fix this.
