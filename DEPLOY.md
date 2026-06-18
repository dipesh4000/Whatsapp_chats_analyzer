# Deployment Guide - WhatsApp Chat Analyzer

## Quick Deployment (5 minutes)

### Option 1: Vercel + Render (Recommended)

#### Step 1: Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Login to Vercel
vercel login

# Deploy frontend
cd frontend
vercel deploy --prod
```

This will:
- Build your Next.js app
- Deploy to Vercel's CDN
- Give you a production URL

**Note your frontend URL:** `https://your-app.vercel.app`

#### Step 2: Deploy Backend to Render

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Select branch: `streamlit-to-whatsapp-ui`
5. Configure:
   - **Name**: `whatsapp-analyzer-api`
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn api:app --host 0.0.0.0 --port 8000`
   - **Plan**: Free tier available
6. Click "Create Web Service"

Wait for deployment (~2 minutes)

**Note your backend URL:** `https://whatsapp-analyzer-api.onrender.com`

#### Step 3: Connect Frontend to Backend

In your Vercel project:
1. Go to Settings → Environment Variables
2. Add: `NEXT_PUBLIC_API_URL = https://whatsapp-analyzer-api.onrender.com`
3. Redeploy

```bash
cd frontend
vercel deploy --prod
```

**Done!** Your app is live! 🎉

---

### Option 2: Docker Compose (Local/Server)

#### Run Everything Locally

```bash
# Install Docker and Docker Compose
# https://docs.docker.com/get-docker/

# Start both services
docker-compose up

# Access:
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

#### Deploy to Server

```bash
# 1. Copy repository to server
git clone https://github.com/dipesh4000/Whatsapp_chats_analyzer.git
cd Whatsapp_chats_analyzer
git checkout streamlit-to-whatsapp-ui

# 2. Build and run
docker-compose up -d

# 3. Access on server IP:
# http://your-server-ip:3000
# http://your-server-ip:8000
```

---

### Option 3: Railway

#### Deploy Both Services

1. Go to [railway.app](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub"
4. Choose repository & branch
5. Railway auto-detects and deploys

Railway will:
- Detect your Node/Python services
- Build and deploy automatically
- Assign URLs to each service

---

### Option 4: AWS Amplify + Lambda

#### Frontend to Amplify

```bash
# Install Amplify CLI
npm i -g @aws-amplify/cli

# Configure
amplify configure

# Deploy
amplify init
amplify publish
```

#### Backend to Lambda

```bash
# Install SAM CLI
sam init

# Deploy
sam deploy --guided
```

---

### Option 5: Traditional Server (Nginx + Gunicorn)

#### Setup

```bash
# SSH into server
ssh user@your-server.com

# Install dependencies
sudo apt update
sudo apt install nodejs npm python3-pip nginx

# Clone and setup
git clone https://github.com/dipesh4000/Whatsapp_chats_analyzer.git
cd Whatsapp_chats_analyzer

# Install requirements
pip install -r requirements.txt
cd frontend && npm install

# Build frontend
npm run build
```

#### Configure Nginx

Create `/etc/nginx/sites-available/whatsapp-analyzer`:

```nginx
upstream backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # API
    location /api {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable it:
```bash
sudo ln -s /etc/nginx/sites-available/whatsapp-analyzer \
           /etc/nginx/sites-enabled/

sudo nginx -t
sudo systemctl restart nginx
```

#### Start Services

```bash
# Terminal 1 - Frontend
cd /path/to/frontend
npm start

# Terminal 2 - Backend
uvicorn api:app --host 0.0.0.0 --port 8000
```

---

## Environment Variables

### Frontend (.env.production)

```
NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

### Backend (.env)

```
# Optional for production
DEBUG=false
LOG_LEVEL=info
```

---

## Verification

After deployment, test with:

```bash
# Test frontend
curl https://your-app.vercel.app

# Test backend
curl https://your-backend.onrender.com/health

# Response should be: {"status": "healthy"}
```

---

## Troubleshooting

### "Cannot connect to API"
- Check backend URL in frontend env vars
- Verify backend is running: `curl /health`
- Check CORS is enabled in `api.py`

### "Build fails on Vercel"
- Ensure `vercel.json` is in root
- Check `frontend/package.json` exists
- Run `npm run build` locally first

### "Backend times out"
- Check Python dependencies installed
- Verify port 8000 is accessible
- Look at deployment logs

### "Port already in use"
```bash
# Find process using port
lsof -i :8000

# Kill it
kill -9 <PID>
```

---

## Domain Setup

### Point Domain to Deployment

**For Vercel:**
1. Go to Vercel Project Settings → Domains
2. Add your domain
3. Update DNS records (Vercel provides instructions)

**For Render:**
1. Go to Render Dashboard → Environment
2. Add custom domain
3. Update DNS CNAME to point to Render

**For AWS/Railway:**
- Follow provider's domain documentation

---

## SSL/HTTPS

All recommended platforms provide free SSL:
- Vercel: ✓ Automatic
- Render: ✓ Automatic
- Railway: ✓ Automatic
- AWS: ✓ With ACM
- Nginx: Use Let's Encrypt

---

## Monitor & Debug

### View Logs

**Vercel:**
```bash
vercel logs
```

**Render:**
```bash
# Via dashboard UI
```

**Docker:**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

---

## Next Steps

1. Choose deployment option (Vercel+Render recommended)
2. Follow the 5-minute quick setup above
3. Test your live application
4. Share the URL!

Questions? Check README.md or create an issue on GitHub.
