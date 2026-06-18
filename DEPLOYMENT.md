# Deployment Guide - WhatsApp Chat Analyzer

## Local Development Setup

### Requirements
- Node.js 18+ LTS
- Python 3.10+
- npm or yarn

### Step 1: Clone and Install Frontend
```bash
cd frontend
npm install
```

### Step 2: Install Python Dependencies
```bash
cd ..
pip install --system -r requirements.txt
```

### Step 3: Start Both Servers

**Terminal 1 - Backend (Port 8000)**
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Frontend (Port 3000)**
```bash
cd frontend
npm run dev
```

Visit: `http://localhost:3000`

---

## Deployment Options

### Option 1: Vercel (Recommended for Next.js)

#### Frontend Deployment
1. Connect your GitHub repo to Vercel
2. Set root directory to `frontend`
3. Build command: `npm run build`
4. Output directory: `.next`

#### Backend Deployment
Deploy FastAPI to a Python-capable platform:
- **Python Anywhere**: https://www.pythonanywhere.com/
- **Render**: https://render.com/
- **Railway**: https://railway.app/
- **Heroku** (discontinued free tier, but still available with paid plans)

#### Configure Frontend for Production Backend
In `frontend/hooks/useFileUpload.ts`, update the API URL:
```typescript
const response = await fetch("https://your-backend-url.com/api/analyze", {
  // ...
});
```

### Option 2: Docker Containerization

#### Create `Dockerfile` in root directory:
```dockerfile
FROM python:3.10-slim as backend-builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM node:18-alpine as frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend .
RUN npm run build

FROM python:3.10-slim
WORKDIR /app
COPY --from=backend-builder /usr/local/lib/python3.10 /usr/local/lib/python3.10
COPY --from=frontend-builder /app/frontend/.next /app/frontend/.next
COPY --from=frontend-builder /app/frontend/public /app/frontend/public
COPY --from=frontend-builder /app/frontend/package*.json /app/frontend/

COPY api.py preprocessor.py helper.py stop_hinglish.txt requirements.txt ./

EXPOSE 8000 3000

CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port 8000 & cd frontend && npm run start"]
```

#### Build and Run
```bash
docker build -t whatsapp-analyzer .
docker run -p 8000:8000 -p 3000:3000 whatsapp-analyzer
```

### Option 3: Traditional Server (Ubuntu/Debian)

#### 1. SSH into your server
```bash
ssh user@your-server.com
cd /opt/whatsapp-analyzer
```

#### 2. Clone the repository
```bash
git clone https://github.com/dipesh4000/Whatsapp_chats_analyzer.git
cd Whatsapp_chats_analyzer
```

#### 3. Setup Backend with Systemd

Create `/etc/systemd/system/whatsapp-analyzer-api.service`:
```ini
[Unit]
Description=WhatsApp Chat Analyzer API
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/whatsapp-analyzer
ExecStart=/usr/bin/python3 -m uvicorn api:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable whatsapp-analyzer-api
sudo systemctl start whatsapp-analyzer-api
```

#### 4. Setup Frontend with Nginx

Create `/etc/nginx/sites-available/whatsapp-analyzer`:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    root /opt/whatsapp-analyzer/frontend/.next;
    
    # Static files with caching
    location /_next/static {
        expires 365d;
        add_header Cache-Control "public, immutable";
    }
    
    # API proxy
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Next.js routes
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/whatsapp-analyzer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. SSL Certificate (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d your-domain.com
```

### Option 4: AWS Deployment

#### Frontend on S3 + CloudFront
1. Build frontend: `cd frontend && npm run build`
2. Upload `.next` directory to S3
3. Configure CloudFront distribution
4. Set API endpoint environment variable

#### Backend on EC2
1. Create EC2 instance (Ubuntu 22.04)
2. Install Python, pip, and systemd setup (see Traditional Server section)
3. Configure security groups to allow port 8000

#### Database (optional, if adding persistence)
- Use AWS RDS for PostgreSQL
- Update backend to connect to RDS

### Option 5: Railway Platform

#### Setup Railway Project
1. Install Railway CLI: `npm i -g @railway/cli`
2. Login: `railway login`
3. Init project: `railway init`

#### Add Services
```bash
# Backend service
railway add --dockerfile Dockerfile.api

# Frontend service
railway add --dockerfile Dockerfile.frontend
```

#### Deploy
```bash
railway up
```

---

## Environment Variables

### Frontend
No env vars needed in production (API URL can be baked in during build)

### Backend
No required env vars for basic functionality

Optional for production:
```
DEBUG=false
CORS_ORIGINS=https://your-domain.com
MAX_UPLOAD_SIZE=50MB
```

---

## Monitoring & Maintenance

### View Backend Logs (Systemd)
```bash
sudo journalctl -u whatsapp-analyzer-api -f
```

### View Frontend Logs (Nginx)
```bash
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### Restart Services
```bash
sudo systemctl restart whatsapp-analyzer-api
sudo systemctl restart nginx
```

### Check Disk Space
```bash
df -h
# Clean old logs if needed
sudo journalctl --vacuum=30d
```

---

## Performance Optimization

### Frontend
- Next.js already includes optimization
- Enable compression in Nginx:
  ```nginx
  gzip on;
  gzip_types text/plain text/css application/json application/javascript;
  ```

### Backend
- Use Gunicorn with multiple workers:
  ```bash
  gunicorn -w 4 -k uvicorn.workers.UvicornWorker api:app
  ```

### Database (if added)
- Add indexes to frequently queried columns
- Use connection pooling
- Regular backups

---

## Troubleshooting

### Backend not responding
```bash
curl http://localhost:8000/health
# Should return: {"status":"ok"}
```

### Frontend shows blank page
- Check browser console (F12 → Console)
- Check Nginx error logs
- Verify .next build directory exists

### File upload fails
- Check file size (default limit: 100MB)
- Verify backend is running
- Check CORS configuration in `api.py`

### CORS errors
Add correct origin to backend:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
)
```

---

## Backup & Recovery

### Backup Code
```bash
git push origin main
```

### Backup Configuration
```bash
tar -czf backup-nginx.tar.gz /etc/nginx/
tar -czf backup-systemd.tar.gz /etc/systemd/system/
```

---

## Security Checklist

- [ ] Enable HTTPS (SSL/TLS)
- [ ] Set strong CORS policies
- [ ] Update Python packages regularly
- [ ] Keep Node.js dependencies updated
- [ ] Configure firewall rules
- [ ] Disable unnecessary services
- [ ] Set up automated backups
- [ ] Monitor logs for suspicious activity
- [ ] Use strong passwords/keys
- [ ] Enable rate limiting (optional)

---

## Support

For deployment issues:
1. Check logs: `journalctl -u whatsapp-analyzer-api -n 50`
2. Test API: `curl http://localhost:8000/docs`
3. Test frontend: Visit your domain
4. Review this guide for your deployment method

## Next Steps

After deployment:
1. Test file upload with sample WhatsApp chat
2. Verify analytics display correctly
3. Monitor performance
4. Set up automated backups
5. Plan for scaling if needed
