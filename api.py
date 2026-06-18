from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import preprocessor
import helper
import json

app = FastAPI(title="WhatsApp Chat Analyzer API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_chat(file: UploadFile = File(...)):
    """
    Analyze a WhatsApp chat export file
    """
    try:
        # Read file content
        content = await file.read()
        data = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Could not read the file. Make sure it's a WhatsApp chat export (.txt) saved in UTF-8."
        )

    try:
        # Preprocess the chat
        df = preprocessor.preprocess(data)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid WhatsApp chat export. Error: {str(e)}"
        )

    if df.empty or len(df) < 2:
        raise HTTPException(
            status_code=400,
            detail="The file was parsed but contains too few messages to analyze."
        )

    # Get list of users
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()

    # Get overall stats
    num_messages, words, num_media_messages, num_links = helper.fetch_stats("Overall", df)

    # Get top users
    _, top_users = helper.most_busy_users(df)
    top_users_list = top_users.head(10).to_dict('records')

    # Build response
    result = {
        "status": "success",
        "totalMessages": int(num_messages),
        "totalWords": int(words),
        "mediaShared": int(num_media_messages),
        "linksShared": int(num_links),
        "totalUsers": len(user_list),
        "users": user_list,
        "topUsers": top_users_list,
        "metadata": {
            "fileName": file.filename,
            "uploadedAt": None
        }
    }

    return result


@app.post("/api/analyze-user")
async def analyze_user(file: UploadFile = File(...), username: str = None):
    """
    Get detailed analysis for a specific user in the chat
    """
    try:
        content = await file.read()
        data = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Could not read the file.")

    try:
        df = preprocessor.preprocess(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid chat export: {str(e)}")

    if not username or username == "Overall":
        selected_user = "Overall"
    else:
        if username not in df['user'].unique():
            raise HTTPException(status_code=404, detail=f"User '{username}' not found in chat")
        selected_user = username

    # Get stats for the user
    num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)

    # Get response time stats
    avg_response_df, _ = helper.response_time_stats(selected_user, df)

    result = {
        "status": "success",
        "user": selected_user,
        "messages": int(num_messages),
        "words": int(words),
        "mediaShared": int(num_media_messages),
        "linksShared": int(num_links),
        "averageResponseTime": round(avg_response_df['avg_response_min'].mean(), 2) if not avg_response_df.empty else None,
    }

    return result


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "WhatsApp Chat Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "analyze": "POST /api/analyze",
            "analyze_user": "POST /api/analyze-user"
        }
    }
