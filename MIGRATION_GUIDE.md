# WhatsApp Chat Analyzer - Streamlit to Next.js Migration

This project has been successfully converted from a Streamlit application to a modern web application using **Next.js** (frontend) and **FastAPI** (backend) with a **WhatsApp-style UI**.

## Project Structure

```
.
├── frontend/                 # Next.js 16 frontend application
│   ├── app/                  # App Router pages and layout
│   ├── components/           # React components
│   │   ├── Sidebar.tsx       # Left sidebar with chat list
│   │   ├── ChatWindow.tsx    # Main analysis display
│   │   ├── ChatBubble.tsx    # WhatsApp-style message bubbles
│   │   ├── AnalyticsPanel.tsx # Statistics display
│   │   └── StatCard.tsx      # Individual stat cards
│   ├── hooks/                # Custom React hooks
│   │   └── useFileUpload.ts  # File upload logic
│   └── globals.css           # Tailwind CSS with WhatsApp colors
├── api.py                    # FastAPI backend server
├── preprocessor.py           # Chat parsing logic (original)
├── helper.py                 # Analysis functions (original)
└── requirements.txt          # Python dependencies
```

## Key Features

### WhatsApp UI Design
- **Dual-panel layout**: Left sidebar for chat list, right panel for analysis
- **Color scheme**: Official WhatsApp colors (teal header, beige background, green bubbles)
- **Chat bubbles**: Authentic WhatsApp-style incoming/outgoing bubbles with read receipts
- **Responsive design**: Mobile-first approach with Tailwind CSS

### Analysis Features
- **Top Statistics**: Total messages, words, media, links, and participants
- **User Statistics**: Shows message count and percentage for each participant
- **Multi-file support**: Analyze multiple chats side-by-side
- **Session-based storage**: Client-side state management (no database)

### Technology Stack
- **Frontend**: Next.js 16, React 19, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.10+
- **Styling**: Tailwind CSS with custom WhatsApp design tokens
- **Icons**: Lucide React

## Getting Started

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.10+ (for backend)
- npm or yarn

### Setup Instructions

#### 1. Install Python Dependencies
```bash
pip install --system -r requirements.txt
```

#### 2. Start the FastAPI Backend Server
```bash
cd /vercel/share/v0-project
uvicorn api:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

#### 3. Start the Next.js Frontend Development Server
```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Using the Application

1. **Open the app**: Navigate to `http://localhost:3000`
2. **Upload a chat**: Click the "Upload Chat" button
3. **Select a WhatsApp export file**: Choose a `.txt` file exported from WhatsApp
4. **View analysis**: The chat statistics and user participation will be displayed
5. **Multiple chats**: Upload multiple chats to analyze them side-by-side

## API Endpoints

### Health Check
```
GET /health
```
Response: `{"status": "ok"}`

### Analyze Chat
```
POST /api/analyze
Content-Type: multipart/form-data

Form Data:
- file: <binary WhatsApp chat export>

Response:
{
  "status": "success",
  "totalMessages": 123,
  "totalWords": 456,
  "mediaShared": 7,
  "linksShared": 3,
  "totalUsers": 5,
  "users": ["Alice", "Bob", "Charlie"],
  "topUsers": [
    {"name": "Alice", "count": 45, "percent": 36.6},
    ...
  ]
}
```

### Analyze Specific User
```
POST /api/analyze-user?username=Alice
Content-Type: multipart/form-data

Form Data:
- file: <binary WhatsApp chat export>

Response:
{
  "status": "success",
  "user": "Alice",
  "messages": 45,
  "words": 234,
  "mediaShared": 2,
  "linksShared": 1,
  "averageResponseTime": 5.2
}
```

## Design System

### Color Palette (WhatsApp Colors)
- **Primary Header**: `#00a884` (WhatsApp Teal)
- **Main Background**: `#efeae2` (Warm Beige)
- **Sidebar Background**: `#f0f2f5` (Light Gray)
- **Outgoing Bubble**: `#d9fdd3` (Light Green)
- **Incoming Bubble**: `#ffffff` (White)
- **Text Dark**: `#111b21` (Dark Blue)
- **Text Light**: `#667781` (Medium Gray)
- **Read Receipt**: `#53bdeb` (Light Blue)

### Typography
- **Font Family**: System sans-serif (Segoe UI, Helvetica Neue, Arial)
- **Headings**: Bold weights with proper hierarchy
- **Body Text**: Regular weight with 1.5 line-height for readability

## Improvements Over Streamlit Version

1. **Better UX**: Interactive dual-panel layout vs. single-page Streamlit
2. **Real-time feedback**: Instant chat list updates without page refreshes
3. **Multi-chat analysis**: Compare multiple chats simultaneously
4. **Scalability**: FastAPI backend can handle concurrent requests
5. **Mobile responsive**: Works on desktop, tablet, and mobile devices
6. **Type safety**: Full TypeScript support on frontend and type hints on backend

## Deployment Options

### Vercel (Recommended for Next.js)
```bash
vercel deploy
```

### Docker
Create a `Dockerfile` to containerize both frontend and backend.

### Traditional Server
Run the frontend build and serve it as static files, with the FastAPI backend on a separate port.

## Development Notes

### Adding New Features
1. **Backend**: Add endpoints to `api.py` using FastAPI decorators
2. **Frontend**: Create components in `components/` and use them in pages
3. **Hooks**: Extract reusable logic into custom hooks in `hooks/`
4. **Styles**: Use Tailwind classes and design tokens from `globals.css`

### Hot Reload
- Frontend: Changes are automatically reflected (HMR enabled)
- Backend: Use `--reload` flag with uvicorn for automatic restarts
  ```bash
  uvicorn api:app --host 0.0.0.0 --port 8000 --reload
  ```

## Common Issues & Solutions

### CORS Errors
The FastAPI backend is configured with CORS middleware allowing all origins. If you need to restrict this, update `api.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Restrict to frontend URL
    ...
)
```

### File Upload Size Limits
FastAPI default limits uploads to large files. Adjust in your server configuration if needed.

### Chat Parsing Errors
Ensure the WhatsApp export format matches:
- `[DATE, TIME] User: Message`
- Example: `[2024-01-15, 09:30 AM] Alice: Hello`

## License

This project extends the original Streamlit implementation with a modern web UI while preserving all analysis functionality.

## Support

For issues or questions:
1. Check the API documentation at `http://localhost:8000/docs`
2. Review browser console for frontend errors (F12 → Console tab)
3. Check server logs for backend errors
