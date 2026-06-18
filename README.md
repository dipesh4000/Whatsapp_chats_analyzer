# WhatsApp Chat Analyzer - Modern Web Application

A production-ready WhatsApp chat analyzer with an authentic WhatsApp-style UI built with **Next.js 16** and **Python FastAPI**. Analyze your WhatsApp chats with beautiful visualizations and detailed statistics.

![WhatsApp Chat Analyzer](https://img.shields.io/badge/Next.js-16-black?style=flat-square) ![FastAPI](https://img.shields.io/badge/FastAPI-Python-green?style=flat-square) ![TypeScript](https://img.shields.io/badge/TypeScript-Ready-blue?style=flat-square) ![License](https://img.shields.io/badge/License-MIT-success?style=flat-square)

## ✨ Features

- **📱 WhatsApp-Style UI** - Authentic WhatsApp Web interface design with dual-panel layout
- **📊 Deep Analytics** - Messages, words, media count, links, and user participation
- **👥 User Statistics** - Per-user message counts with contribution percentages
- **⚡ Fast Processing** - Python backend handles large chat files efficiently
- **🔄 Multi-Chat Support** - Analyze and compare multiple WhatsApp exports
- **📲 Fully Responsive** - Works seamlessly on desktop, tablet, and mobile
- **🎨 Modern Design** - Clean interface with proper WhatsApp theming and colors
- **🔒 Client-Side Storage** - Session-based analysis (no permanent storage)

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm/yarn
- Python 3.9+
- A WhatsApp chat export file (.txt)

### Installation

```bash
# Clone the repository
git clone https://github.com/dipesh4000/Whatsapp_chats_analyzer.git
cd Whatsapp_chats_analyzer

# Install frontend dependencies
cd frontend
npm install

# Install Python backend dependencies (from project root)
cd ..
pip install -r requirements.txt
```

### Development

**Terminal 1 - Start Frontend:**
```bash
cd frontend
npm run dev
# Opens http://localhost:3000
```

**Terminal 2 - Start Backend:**
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
# API available at http://localhost:8000
```

Visit [http://localhost:3000](http://localhost:3000) and upload a WhatsApp chat!

## 📁 Project Structure

```
├── frontend/                      # Next.js 16 Application
│   ├── app/
│   │   ├── page.tsx              # Main analyzer page
│   │   ├── layout.tsx            # Root layout
│   │   └── globals.css           # WhatsApp theme (Tailwind v4)
│   ├── components/
│   │   ├── Sidebar.tsx           # Chat list & upload
│   │   ├── ChatWindow.tsx        # Main analysis display
│   │   ├── ChatBubble.tsx        # WhatsApp message bubbles
│   │   ├── AnalyticsPanel.tsx    # Statistics container
│   │   ├── StatCard.tsx          # Individual stat cards
│   │   └── [other components]
│   ├── hooks/
│   │   └── useFileUpload.ts      # File upload handler
│   └── package.json
├── api.py                         # FastAPI backend
├── preprocessor.py               # Chat parsing & preprocessing
├── helper.py                     # Analysis functions
├── requirements.txt              # Python dependencies
├── sample_chat.txt               # Example WhatsApp export
├── DEPLOYMENT.md                 # Deployment guide
├── CONVERSION_SUMMARY.md         # Migration documentation
└── README.md                     # This file
```

## 🎨 WhatsApp Color Palette

The app uses the authentic WhatsApp color scheme:

```
Primary Teal:     #00a884
Background:       #efeae2  (warm beige)
Sidebar:          #f0f2f5  (light gray)
Bubble Out:       #d9fdd3  (light green)
Bubble In:        #ffffff  (white)
Text Dark:        #111b21  (almost black)
Text Light:       #667781  (medium gray)
```

## 📤 How to Export WhatsApp Chat

### From WhatsApp Web
1. Open any chat
2. Click the menu (⋮) → More → Export chat
3. Choose **Without Media** (text-only)
4. Save the `.txt` file
5. Upload in the analyzer

### Supported Formats
- 24-hour: `20/11/25, 22:37 - Name: Message`
- 12-hour: `1/1/25, 10:30 am - Name: Message`
- System messages automatically handled

## 🔌 API Documentation

### Upload & Analyze
**POST** `/api/analyze`

Upload a WhatsApp chat file for analysis.

**Request:**
```bash
curl -X POST -F "file=@chat.txt" http://localhost:8000/api/analyze
```

**Response:**
```json
{
  "totalMessages": 1234,
  "totalWords": 15234,
  "totalUsers": 5,
  "mediaShared": 42,
  "linksShared": 18,
  "topUsers": [
    {"name": "John", "percent": 25.5},
    {"name": "Jane", "percent": 22.3}
  ]
}
```

### Health Check
**GET** `/health`
```json
{"status": "healthy"}
```

## 🛠 Technology Stack

### Frontend
- **Next.js 16** - React framework with Server Components
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS v4** - Utility-first styling
- **Lucide React** - Icon library
- **React 19** - Latest React features

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Python 3.9+** - Async-ready Python

## 📦 Installation & Dependencies

**Python Requirements:**
```
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
pandas==2.1.3
matplotlib==3.8.2
seaborn==0.13.0
wordcloud==1.9.3
urlextract==1.9.0
python-dateutil==2.8.2
```

**Node Requirements:**
- Next.js 16
- React 19
- TypeScript 5
- Tailwind CSS 4

## 🚀 Deployment

### Vercel (Recommended - Free Tier Available)
```bash
cd frontend
npm i -g vercel
vercel deploy
```

### Render/Railway
Deploy FastAPI backend:
```bash
# Create Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]

# Deploy to Render or Railway
```

### Docker Compose (Local)
```bash
docker-compose up
```

## ⚙️ Environment Variables

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend (.env):**
```
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
```

## 🎯 Features in Detail

### Analytics Provided
- **Total Messages** - Count of all messages
- **Total Words** - Sum of all words
- **Participants** - Number of unique users
- **Media Files** - Images, videos, documents shared
- **Links** - URLs shared in chat
- **User Breakdown** - Percentage contribution per user

### UI Features
- Real-time file upload with progress
- Multi-chat comparison
- Search and filter functionality
- Responsive design (mobile-first)
- Dark/Light theme ready
- Keyboard shortcuts support

## ⚡ Performance

- **Frontend**: Optimized with Next.js Server Components & Tailwind CSS
- **Backend**: Fast Python processing with efficient regex parsing
- **Upload**: Streaming support for large files
- **UI**: Zero layout shift with Tailwind spacing system

## 🐛 Troubleshooting

### "Failed to connect to API"
- Ensure FastAPI running: `uvicorn api:app --port 8000`
- Check firewall allows port 8000
- Verify `NEXT_PUBLIC_API_URL` environment variable

### "File format not recognized"
- Ensure exported from WhatsApp (not email forward)
- File must be `.txt` format
- Check file hasn't been renamed/modified

### "Processing times out"
- Try with smaller chat first
- Check system resources (RAM/CPU)
- Large chats (10k+ messages) may take 5-10 seconds

### "CORS errors"
- Backend CORS is enabled by default
- For custom deployments, check `api.py` CORS settings

## 📚 Additional Resources

- **[Conversion Guide](./CONVERSION_SUMMARY.md)** - Streamlit to Next.js migration details
- **[Deployment Guide](./DEPLOYMENT.md)** - Detailed deployment instructions
- **[Migration Guide](./MIGRATION_GUIDE.md)** - Architecture and setup docs

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙋 Support

- **Issues** - Report bugs on GitHub Issues
- **Discussions** - Ask questions in GitHub Discussions
- **Documentation** - Check docs/ folder for detailed guides

## 🎉 Changelog

### v2.0.0 (Current)
- Converted from Streamlit to Next.js 16
- Implemented WhatsApp Web UI design
- Built FastAPI backend for analysis
- Added TypeScript for type safety
- Improved performance with Server Components
- Session-based client-side storage
- Better responsive design

### v1.0.0 (Streamlit)
- Initial Streamlit implementation
- Basic statistics and visualizations
- Simple file upload interface

---

**Made with ❤️ by the WhatsApp Analyzer team**

Give us a ⭐ if you find this project helpful!
