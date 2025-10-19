# YouTube Shorts Creator

An AI-powered application that automatically transforms YouTube videos into engaging short clips (20-30 seconds each) using advanced speech recognition and NLP analysis.

## Features

- 🎬 **AI-Powered Analysis**: Uses OpenAI's Whisper model for accurate speech-to-text transcription
- 🧠 **Smart Segment Detection**: NLP algorithms identify the most engaging moments based on keywords, sentiment, and content quality
- ✂️ **Automatic Clip Creation**: Generates 5-7 optimized shorts from any YouTube video
- 🎥 **Video Preview**: Built-in player to preview all generated shorts
- 💾 **Easy Download**: One-click download for each short in MP4 format
- 🎨 **Modern UI**: Beautiful glassmorphism design with real-time progress updates
- 🆓 **100% Free**: No API costs - uses open-source models

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Local Setup (Windows)](#local-setup-windows)
3. [Local Setup (Linux/Mac)](#local-setup-linuxmac)
4. [Cloud Deployment](#cloud-deployment)
5. [How It Works](#how-it-works)
6. [API Documentation](#api-documentation)
7. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Configuration (Local Development)

**Hardware:**
- **CPU**: 4 cores / 8 threads (Intel Core i5 or AMD Ryzen 5 equivalent)
- **RAM**: 8 GB minimum, 16 GB recommended
- **Storage**: 20 GB free space (for dependencies and video processing)
- **GPU**: Not required, but beneficial for faster transcription

**Software:**
- **OS**: Windows 10/11, Ubuntu 20.04+, or macOS 10.15+
- **Python**: 3.11 or higher
- **Node.js**: 20.x or higher
- **MongoDB**: 7.0 or higher
- **FFmpeg**: Latest version

**Network:**
- Stable internet connection for downloading YouTube videos

### Recommended Configuration (Production Server)

**Hardware:**
- **CPU**: 8 cores / 16 threads (Intel Xeon, AMD EPYC, or cloud equivalent)
- **RAM**: 16 GB minimum, 32 GB recommended
- **Storage**: 100 GB SSD (fast I/O for video processing)
- **GPU**: Optional - NVIDIA GPU with CUDA support for 4x faster transcription

**Software:**
- Same as minimum + Docker (for containerized deployment)

**Performance Notes:**
- Each video processing job takes 2-5 minutes depending on video length
- Whisper transcription is CPU-intensive (expect 100% usage during processing)
- Concurrent processing supported but resource-intensive

---

## Local Setup (Windows)

### Step 1: Install Prerequisites

#### 1.1 Install Python 3.11

1. Download Python 3.11 from [python.org](https://www.python.org/downloads/)
2. During installation, **check "Add Python to PATH"**
3. Verify installation:
   ```cmd
   python --version
   ```
   Should show: `Python 3.11.x`

#### 1.2 Install Node.js

1. Download Node.js 20.x from [nodejs.org](https://nodejs.org/)
2. Run the installer with default settings
3. Verify installation:
   ```cmd
   node --version
   npm --version
   ```

#### 1.3 Install MongoDB

1. Download MongoDB Community Server from [mongodb.com](https://www.mongodb.com/try/download/community)
2. Install with default settings
3. MongoDB will run as a Windows Service automatically
4. Verify installation:
   ```cmd
   mongosh --version
   ```

#### 1.4 Install FFmpeg

1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg`
3. Add to PATH:
   - Open "Environment Variables" in System Settings
   - Edit "Path" variable
   - Add `C:\ffmpeg\bin`
4. Verify installation:
   ```cmd
   ffmpeg -version
   ```

#### 1.5 Install Yarn (Package Manager)

```cmd
npm install -g yarn
```

### Step 2: Clone and Setup Project

```cmd
# Clone or download the project
cd path\to\youtube-shorts-creator

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ..\frontend
yarn install
```

### Step 3: Configure Environment Variables

#### Backend Configuration

Create/Edit `backend/.env`:

```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=youtube_shorts_db
CORS_ORIGINS=http://localhost:3000
```

#### Frontend Configuration

Create/Edit `frontend/.env`:

```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

### Step 4: Run the Application

**Terminal 1 - Start MongoDB** (if not running as service):
```cmd
mongod --dbpath C:\data\db
```

**Terminal 2 - Start Backend**:
```cmd
cd backend
venv\Scripts\activate
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

**Terminal 3 - Start Frontend**:
```cmd
cd frontend
yarn start
```

### Step 5: Access the Application

Open your browser and navigate to:
```
http://localhost:3000
```

---

## Local Setup (Linux/Mac)

### Step 1: Install Prerequisites

```bash
# Update package manager
# Ubuntu/Debian:
sudo apt update

# macOS:
brew update

# Install Python 3.11
# Ubuntu/Debian:
sudo apt install python3.11 python3.11-venv python3-pip

# macOS:
brew install python@3.11

# Install Node.js 20
# Ubuntu/Debian:
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install nodejs

# macOS:
brew install node@20

# Install MongoDB
# Ubuntu/Debian:
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install mongodb-org

# macOS:
brew tap mongodb/brew
brew install mongodb-community@7.0

# Install FFmpeg
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Install Yarn
npm install -g yarn
```

### Step 2: Setup and Run

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
yarn install

# Start MongoDB (if not running as service)
sudo systemctl start mongod  # Linux
brew services start mongodb-community@7.0  # macOS

# Start backend (in terminal 1)
cd backend
source ../venv/bin/activate
uvicorn server:app --reload --host 0.0.0.0 --port 8001

# Start frontend (in terminal 2)
cd frontend
yarn start
```

Access at: `http://localhost:3000`

---

## Cloud Deployment

### Option 1: Free Tier Cloud Platforms

#### Railway.app (Recommended - Free $5/month credit)

**Requirements:**
- GitHub account
- Railway account

**Steps:**

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin your-repo-url
   git push -u origin main
   ```

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will auto-detect and deploy

3. **Configure Services:**
   
   Add MongoDB:
   - Click "+ New" → "Database" → "MongoDB"
   - Copy the connection string

   Configure Backend:
   - Go to backend service settings
   - Add environment variables:
     ```
     MONGO_URL=<your-mongodb-connection-string>
     DB_NAME=youtube_shorts_db
     CORS_ORIGINS=*
     ```
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`

   Configure Frontend:
   - Add environment variable:
     ```
     REACT_APP_BACKEND_URL=<your-backend-url>
     ```
   - Build command: `yarn install && yarn build`
   - Start command: `npx serve -s build -l $PORT`

**Cost:** Free for light usage, ~$5-10/month for moderate use

---

#### Render.com (Free Tier Available)

**Steps:**

1. **Create Web Services:**
   
   Backend:
   - Go to [render.com](https://render.com)
   - New → Web Service
   - Connect GitHub repo
   - Configure:
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
     - Environment Variables: Add `MONGO_URL`, `DB_NAME`

   Frontend:
   - New → Static Site
   - Build Command: `cd frontend && yarn install && yarn build`
   - Publish Directory: `frontend/build`

2. **Add MongoDB:**
   - Use MongoDB Atlas (free 512MB cluster)
   - Or upgrade Render plan for managed database

**Cost:** Free tier available (services sleep after inactivity), $7/month for always-on

---

#### Fly.io (Free Allowance)

**Steps:**

1. **Install Fly CLI:**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Initialize and Deploy:**
   ```bash
   fly auth login
   fly launch
   ```

3. **Configure:**
   - Choose region closest to users
   - Add Postgres or use MongoDB Atlas
   - Set environment variables via dashboard

**Cost:** Free allowance includes 3 shared-cpu VMs, upgrade as needed

---

### Option 2: VPS Deployment (DigitalOcean, AWS, Linode)

**Minimum Server Requirements:**
- 2 GB RAM (4 GB recommended)
- 2 vCPU cores (4 recommended)
- 25 GB SSD storage
- Ubuntu 22.04 LTS

**Cost:** Starting at $6-12/month

**Deployment Steps:**

```bash
# 1. SSH into server
ssh root@your-server-ip

# 2. Update system
apt update && apt upgrade -y

# 3. Install dependencies (same as local Linux setup)
# ... follow Linux installation steps above

# 4. Install and configure Nginx
apt install nginx
nano /etc/nginx/sites-available/youtube-shorts

# Add configuration:
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
    }
}

# Enable site
ln -s /etc/nginx/sites-available/youtube-shorts /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx

# 5. Setup systemd services for auto-restart

# Backend service
nano /etc/systemd/system/youtube-shorts-backend.service

[Unit]
Description=YouTube Shorts Creator Backend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/app/backend
Environment="PATH=/app/venv/bin"
ExecStart=/app/venv/bin/uvicorn server:app --host 0.0.0.0 --port 8001
Restart=always

[Install]
WantedBy=multi-user.target

# Frontend service
nano /etc/systemd/system/youtube-shorts-frontend.service

[Unit]
Description=YouTube Shorts Creator Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/app/frontend
ExecStart=/usr/bin/yarn start
Restart=always
Environment="PORT=3000"

[Install]
WantedBy=multi-user.target

# Start services
systemctl daemon-reload
systemctl enable youtube-shorts-backend youtube-shorts-frontend
systemctl start youtube-shorts-backend youtube-shorts-frontend

# 6. Setup SSL (optional but recommended)
apt install certbot python3-certbot-nginx
certbot --nginx -d your-domain.com
```

---

### Option 3: Docker Deployment

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:7.0
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      - MONGO_URL=mongodb://mongodb:27017
      - DB_NAME=youtube_shorts_db
      - CORS_ORIGINS=*
    depends_on:
      - mongodb
    volumes:
      - ./backend/videos:/app/videos
      - ./backend/shorts:/app/shorts

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_BACKEND_URL=http://localhost:8001
    depends_on:
      - backend

volumes:
  mongodb_data:
```

**Deploy:**
```bash
docker-compose up -d
```

---

## How It Works

### Architecture Overview

```
User Input (YouTube URL)
    ↓
Frontend (React)
    ↓
Backend API (FastAPI)
    ↓
┌────────────────────────────────────┐
│ 1. Download Video (yt-dlp)         │
│ 2. Extract Audio (ffmpeg)          │
│ 3. Transcribe (Whisper AI)         │
│ 4. Analyze Segments (NLP)          │
│ 5. Create Clips (ffmpeg)           │
│ 6. Store in MongoDB                │
└────────────────────────────────────┘
    ↓
Frontend displays shorts with preview & download
```

### Processing Pipeline

1. **Video Download**: Uses `yt-dlp` to download YouTube video in best quality
2. **Audio Extraction**: FFmpeg extracts audio in WAV format (16kHz, mono)
3. **Transcription**: Whisper model transcribes audio with word-level timestamps
4. **Analysis**: Custom NLP algorithm scores segments based on:
   - Exciting keywords (amazing, incredible, etc.)
   - Questions and exclamations
   - Content density
   - Natural sentence boundaries
5. **Clip Creation**: Top-scored segments are extracted as 20-30 second videos
6. **Storage**: Clips saved to file system, metadata to MongoDB

### AI Models Used

- **Whisper Base**: 74M parameters, ~1GB RAM, processes ~5min video in 2-3 minutes
- Alternative models available: tiny (39M), small (244M), medium (769M), large (1550M)

---

## API Documentation

### Endpoints

#### `GET /api/`
Health check endpoint

**Response:**
```json
{
  "message": "YouTube Shorts Creator API"
}
```

---

#### `POST /api/jobs`
Create a new video processing job

**Request Body:**
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=..."
}
```

**Response:**
```json
{
  "id": "uuid",
  "youtube_url": "...",
  "status": "pending",
  "progress": "",
  "error_message": null,
  "shorts": [],
  "created_at": "2024-01-01T00:00:00Z",
  "completed_at": null
}
```

---

#### `GET /api/jobs/{job_id}`
Get job status and results

**Response:**
```json
{
  "id": "uuid",
  "status": "completed",
  "progress": "Processing complete!",
  "shorts": [
    {
      "id": "uuid",
      "start_time": 10.5,
      "end_time": 35.2,
      "duration": 24.7,
      "transcript_text": "...",
      "video_url": "/shorts/uuid_short_1.mp4",
      "score": 8.5
    }
  ]
}
```

**Status Values:**
- `pending`: Job created, waiting to start
- `processing`: Currently processing video
- `completed`: Successfully generated shorts
- `failed`: Processing failed (see error_message)

---

#### `GET /api/jobs`
Get all jobs (sorted by creation date)

**Response:** Array of job objects

---

#### `GET /api/download/{filename}`
Download a short video file

**Response:** MP4 video file with proper headers for download

---

## Troubleshooting

### Common Issues

#### 1. "Module not found" errors

**Solution:**
```bash
# Reactivate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r backend/requirements.txt
```

---

#### 2. MongoDB connection failed

**Solution:**
- Check if MongoDB is running:
  ```bash
  # Linux
  sudo systemctl status mongod
  
  # Windows
  services.msc (look for MongoDB)
  
  # Mac
  brew services list
  ```
- Verify `MONGO_URL` in `.env` file
- Default connection: `mongodb://localhost:27017`

---

#### 3. FFmpeg not found

**Solution:**
- Verify FFmpeg is in PATH:
  ```bash
  ffmpeg -version
  ```
- Reinstall FFmpeg if needed (see installation steps above)

---

#### 4. Whisper model download fails

**Issue:** First run downloads ~150MB model

**Solution:**
- Ensure stable internet connection
- Model downloads to `~/.cache/whisper/`
- If stuck, manually download from [OpenAI Whisper releases](https://github.com/openai/whisper/discussions/63)

---

#### 5. "Too Many Requests" error from YouTube

**Issue:** YouTube rate limiting

**Solution:**
- Wait 5-10 minutes before trying again
- Use longer, less popular videos
- For production, consider using YouTube API with authentication

---

#### 6. High CPU usage during processing

**Expected Behavior:** Whisper transcription uses 100% CPU

**Optimization options:**
- Use smaller Whisper model (change `base` to `tiny` in `server.py` line 33)
- Process videos sequentially instead of concurrently
- Add GPU support for faster processing

---

#### 7. Download button not working

**Solution:**
- Check browser console for errors
- Verify `/api/download/` endpoint is accessible
- Check CORS settings if frontend/backend on different domains

---

### Performance Optimization

**For Faster Processing:**

1. **Use Smaller Whisper Model:**
   ```python
   # In server.py, line 33
   WHISPER_MODEL = whisper.load_model("tiny")  # Fastest
   # Options: tiny, base, small, medium, large
   ```

2. **Enable GPU Acceleration:**
   ```bash
   # Install PyTorch with CUDA
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Limit Concurrent Jobs:**
   - Add queue system
   - Process one job at a time
   - Implement job prioritization

---

## Project Structure

```
youtube-shorts-creator/
├── backend/
│   ├── server.py              # Main FastAPI application
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Backend configuration
│   ├── videos/               # Temporary video storage
│   └── shorts/               # Generated short clips
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styling
│   │   └── components/       # UI components
│   ├── public/
│   ├── package.json          # Node dependencies
│   └── .env                  # Frontend configuration
├── README.md                 # This file
└── docker-compose.yml        # Docker setup (optional)
```

---

## Tech Stack

**Backend:**
- FastAPI (Python web framework)
- Motor (Async MongoDB driver)
- yt-dlp (YouTube downloader)
- FFmpeg (Video processing)
- Whisper (AI speech recognition)
- Pydantic (Data validation)

**Frontend:**
- React 19
- Axios (HTTP client)
- Shadcn UI (Component library)
- Tailwind CSS (Styling)
- Sonner (Toast notifications)
- Lucide React (Icons)

**Database:**
- MongoDB (Document storage)

**Infrastructure:**
- Uvicorn (ASGI server)
- Nginx (Reverse proxy - production)
- Docker (Containerization - optional)

---

## License

MIT License - Feel free to use and modify for your projects

---

## Support & Contributing

**Issues:** Please open an issue on GitHub for bugs or feature requests

**Contributing:** Pull requests are welcome!

**Performance Tips:**
- First run will download Whisper model (~150MB)
- Processing time: 2-5 minutes per video (depending on length)
- Disk space: ~500MB per processed video (temporary, cleaned up after)

---

## Credits

- **OpenAI Whisper**: Speech recognition model
- **yt-dlp**: YouTube downloading
- **FFmpeg**: Video processing
- **Shadcn UI**: Component library

---

**Built with ❤️ for content creators**
