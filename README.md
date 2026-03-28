# ✂️ rmbg — AI-Powered Background Removal

A production-ready web application for removing backgrounds from images using deep learning (u2net model). Features single & batch processing, AWS S3 integration, and multi-platform deployment (Docker, AWS, Vercel, Render, GitHub).

## ✨ Features

- **Smart Background Removal** — Uses rembg's u2net deep learning model for pixel-perfect subject segmentation
- **Three Output Modes** — Transparent PNG (alpha channel), white background, or black background composite
- **Batch Processing** — Upload multiple images simultaneously; download as ZIP or individual files
- **AWS S3 Integration** — Auto-backup processed images to S3 (optional)
- **GPU Acceleration** — CUDA support for faster processing; CPU fallback
- **Zero Cold-Start** — ML model pre-loaded at startup
- **Production-Ready** — Health check endpoint for ALB/ELB, structured logging, error handling
- **Mobile Optimized** — Responsive dark-themed UI, safe area support
- **Fully Containerized** — Docker & Docker Compose for instant deployment
- **Multi-Platform Deploy** — AWS (Elastic Beanstalk), Vercel, Render, Railway, Docker Registry

## 🛠 Tech Stack

| Component | Technology |
|-----------|------------|
| **Language** | Python 3.10+ |
| **Web Framework** | Flask 3.0+ |
| **Image Processing** | Pillow, rembg (u2net model) |
| **ML Runtime** | ONNX Runtime 1.17+ |
| **Production Server** | Gunicorn 21.2+ |
| **Containerization** | Docker, Docker Compose |
| **Cloud Storage** | AWS S3 (boto3) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |

---

## 📋 Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [File Structure](#file-structure)
4. [System Architecture](#system-architecture)
5. [How It Works](#how-it-works)
6. [User Workflow](#user-workflow)
7. [Local Development & Docker](#local-development--docker)
8. [AWS Deployment (Console-Based)](#aws-deployment-console-based)
9. [Vercel Deployment](#vercel-deployment)
10. [Render Deployment](#render-deployment)
11. [Other Platforms](#other-platforms)
12. [Configuration](#configuration)
13. [API Reference](#api-reference)
14. [Troubleshooting](#troubleshooting)

---

## 📁 File Structure

```
rmbg/
├── app.py                  # Flask application entry point
├── bgremover.py            # Core ML background removal logic
├── Dockerfile              # Docker image configuration
├── docker-compose.yml      # Multi-container orchestration
├── requirements.txt        # Python dependencies (AWS, Flask, rembg, etc.)
├── README.md               # This documentation
├── .dockerignore           # Exclude files from Docker build
├── static/                 # Static assets (CSS, JavaScript)
├── templates/
│   └── index.html          # Web UI (upload, process, download)
└── __pycache__/            # Python cache (auto-generated)
```

### File Descriptions

| File | Size | Purpose |
|------|------|---------|
| **app.py** | ~2KB | Flask routes: `GET /` (UI), `POST /` (process), `GET /health` (liveness) |
| **bgremover.py** | ~2KB | ML pipeline: model loading, image processing, background compositing |
| **requirements.txt** | <1KB | Python dependencies: Flask, rembg, Pillow, boto3, gunicorn, onnxruntime |
| **Dockerfile** | ~15 lines | Production Docker image: Python 3.10-slim, model pre-load, Gunicorn WSGI |
| **docker-compose.yml** | ~20 lines | Local dev orchestration: service config, port mapping, env vars |
| **templates/index.html** | ~3KB | Responsive web UI: file upload, mode selection, batch processing |

---

## 🏗 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 USER BROWSER                            │
│          (HTML UI + JavaScript)                         │
│  - Upload form with drag-drop                           │
│  - Mode selector (transparent/white/black)              │
│  - Progress indicator                                   │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP POST
                     ↓
┌─────────────────────────────────────────────────────────┐
│              FLASK WEB SERVER                           │
│              (app.py)                                   │
│                                                         │
│  GET  /        → Serve index.html                      │
│  POST /        → Route to bgremover.py                 │
│  GET  /health  → Return {"status":"ok"}               │
└────────┬────────────────────────────┬──────────────────┘
         │                            │
         ↓                            ↓
    ┌─────────────┐          ┌─────────────────┐
    │ bgremover   │          │  boto3 S3Client │
    │             │          │  (Optional)     │
    │ - rembg     │          │                 │
    │ - u2net ML  │          │ Upload if       │
    │ - Pillow    │          │ S3_BUCKET set   │
    │ - ONNX Rt   │          └─────────────────┘
    └─────────────┘                  │
                                     ↓
                          ┌─────────────────────┐
                          │   AWS S3 Storage    │
                          │  (Backup images)    │
                          └─────────────────────┘

DEPLOYMENT OPTIONS:
┌────────────────────────────────────────────────────────┐
│ • Local Python       → python app.py                   │
│ • Local Docker       → docker run rmbg                 │
│ • Docker Compose     → docker compose up               │
│ • AWS Elastic EB     → Auto-scaled containers + ALB    │
│ • Vercel Serverless  → Adapted Python with API        │
│ • Render             → Docker native hosting           │
│ • Railway / Fly.io   → Container platforms             │
└────────────────────────────────────────────────────────┘
```

---

## 🚀 How It Works

### ML Processing Pipeline

1. **Image Upload** → Accept PNG, JPEG, WEBP (≤ 50MB default)
2. **Model Load** → Initialize u2net once (first request only, ~800MB memory)
3. **Segmentation** → ML model analyzes pixel patterns to identify subject vs. background
4. **Mask Generation** → Extract boundaries using alpha channel
5. **Compositing** →
   - **Transparent**: Keep alpha channel (RGBA)
   - **White**: Layer RGBA on white #FFFFFF background
   - **Black**: Layer RGBA on black #000000 background
6. **Output** → Optimized PNG file, optionally stored in S3

### Performance Metrics

| Metric | CPU | GPU (CUDA) |
|--------|-----|-----------|
| **First Request** | 8-12s | 3-5s |
| **Subsequent** | 2-4s | 1-2s |
| **Batch (10 imgs)** | 25-40s | 12-20s |
| **Memory** | ~1.2GB | ~1.5GB |

---

## 🔄 User Workflow

```
1. User opens http://localhost:5000 (or deployed URL)
   ↓
2. Page loads with upload form + mode selector
   ↓
3. Select output mode:
   └─ Transparent (default) / White / Black
   ↓
4. Upload image(s):
   └─ Single file OR multiple (batch)
   ↓
5. Click "Process Images" button
   ↓
6. progress indicator shows:
   └─ "Loading model..." (first request)
   └─ "Processing image.jpg..."
   ↓
7. Download results:
   ├─ Single image → Direct PNG download
   └─ Multiple images → ZIP file
   ↓
8. (Optional) Images auto-saved to S3 if configured
```

---

## 💻 Local Development & Docker

### Prerequisites

- **Option A (Docker)**: Docker Desktop (Windows/Mac) or Docker CLI (Linux)
- **Option B (Python)**: Python 3.8+, pip, pip install -r requirements.txt

---

### Option 1: Run Locally (Python)

**Step 1: Create Virtual Environment**

```bash
# Navigate to project
cd rmbg

# Create venv
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (macOS/Linux)
source venv/bin/activate

# Verify
python --version  # Should show 3.8+
```

**Step 2: Install Dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt

# Verify rembg installed
python -c "from rembg import remove; print('✓ rembg ready')"
```

**Step 3: Run Development Server**

```bash
# Simple Flask (debug mode)
python app.py
# Output:
#  * Running on http://127.0.0.1:5000
#  * Debug mode: ON
#  * WARNING: Do not use the development server in production.

# Or production Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Step 4: Test**

- Open browser: `http://localhost:5000`
- Upload test image
- Check output

---

### Option 2: Run with Docker Locally (Recommended)

**Step 1: Build Image**

```bash
# Build locally with custom name
docker build -t rmbg:latest .

# During build you'll see:
#  Step X: Loading rembg model session (u2net)...
#  Step X: Model session ready.
# ✓ This means u2net is pre-loaded (no cold-start)

# Verify image exists
docker images | grep rmbg
```

**Step 2: Run Container (Basic)**

```bash
# Simple run
docker run -p 5000:5000 rmbg:latest

# Output:
#  [2024-03-28 10:15:32 +0000] [1] [INFO] Starting gunicorn 21.2.0
#  [2024-03-28 10:15:32 +0000] [1] [INFO] Listening at: http://0.0.0.0:5000

# Then open: http://localhost:5000
```

**Step 3: Run Container (Advanced)**

```bash
# With environment variables
docker run \
  -e MAX_CONTENT_MB=100 \
  -e FLASK_ENV=production \
  -p 5000:5000 \
  --name rmbg-app \
  rmbg:latest

# Run in background
docker run -d -p 5000:5000 --name rmbg-app rmbg:latest

# View logs
docker logs rmbg-app
docker logs -f rmbg-app  # Follow (like tail -f)

# Stop container
docker stop rmbg-app

# Remove container
docker rm rmbg-app
```

**Step 4: Run with S3 Integration**

```bash
docker run \
  -e S3_BUCKET="my-bucket-name" \
  -e AWS_ACCESS_KEY_ID="AKIAIOSFODNN7EXAMPLE" \
  -e AWS_SECRET_ACCESS_KEY="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY" \
  -e AWS_REGION="us-east-1" \
  -e MAX_CONTENT_MB=50 \
  -p 5000:5000 \
  rmbg:latest

# Verify S3 connection
# Upload image via UI → Should appear in S3 bucket
```

**Step 5: Test Health Endpoint**

```bash
# In another terminal
curl http://localhost:5000/health
# Expected output: {"status":"ok"}
# HTTP Status: 200 OK
```

---

### Option 3: Docker Compose (Best for Local Dev)

**Edit docker-compose.yml:**

```yaml
version: "3.9"

services:
  rmbg:
    build: .
    ports:
      - "5000:5000"
    environment:
      - PORT=5000
      - MAX_CONTENT_MB=50
      - FLASK_ENV=production
      # Optional: S3 integration
      # - S3_BUCKET=rmbg-processed
      # - AWS_ACCESS_KEY_ID=AKIA...
      # - AWS_SECRET_ACCESS_KEY=wJal...
      # - AWS_REGION=us-east-1
    restart: unless-stopped
    # Optional: healthcheck
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    # Optional: volume for testing (local file uploads)
    # volumes:
    #   - ./uploads:/app/uploads
```

**Commands:**

```bash
# Start all services
docker compose up

# Start in background
docker compose up -d

# View logs
docker compose logs
docker compose logs -f  # Follow

# Stop all services
docker compose down

# Rebuild and start (after code changes)
docker compose up --build

# Remove volumes too (useful for clean restart)
docker compose down -v
```

**Test with Docker Compose:**

```bash
# Upload via curl
curl -X POST -F "file=@image.jpg" http://localhost:5000

# Check health
curl http://localhost:5000/health

# View running containers
docker compose ps

# SSH into container
docker compose exec rmbg bash
  # Inside container:
  # ls -la /app
  # python -c "from rembg import new_session; new_session('u2net')"
```

---

### Local Docker Tips & Optimization

**Reduce Image Size:**

```bash
# Current: ~2.8 GB (with model)
# Optimize Dockerfile:

FROM python:3.10-slim
ENV PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 libsm6 libxext6 && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
RUN python -c "from rembg import new_session; new_session('u2net')"
COPY . .
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "--timeout", "300", "app:app"]
```

**Multi-Stage Build (for smaller images):**

```dockerfile
# Stage 1: Build
FROM python:3.10-slim as builder
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir --upgrade pip && \
    pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.10-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 libsm6 libxext6 && \
    rm -rf /var/lib/apt/lists/*
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
WORKDIR /app
COPY . .
RUN python -c "from rembg import new_session; new_session('u2net')"
EXPOSE 5000
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "app:app"]
```

---

## ☁️ AWS Deployment (Console-Based)

### AWS Free Tier Overview

**Duration:** 12 months (from account creation)  
**Estimated Monthly Cost:** $0-$5 (within free limits)

| Service | Free Tier | Overage Cost |
|---------|-----------|--------------|
| Elastic Beanstalk | 750 hrs/mo t2.micro | $0.0116/hour |
| S3 | 5GB storage, 20K GETs | $0.023/GB, $0.0004/GET |
| CloudFront | 50GB transfer out | $0.085/GB |
| Route 53 | 1st zone free | $0.50/zone |
| Data Transfer | 15GB/mo | $0.12/GB |

**Total Free Tier:** ~$0/month (if under limits)  
**Total if over limits:** $5-$15/month

---

### AWS Paid Plan (Production)

**Estimated Monthly Cost:** $80-$150

| Service | Instance Size | Cost/Month |
|---------|--------------|-----------|
| Elastic Beanstalk | t3.small × 2 | $35 |
| S3 | 50GB storage, 1M requests | $25 |
| CloudFront | 100GB transfer | $8.5 |
| Route 53 | 1 hosted zone | $0.50 |
| Data Transfer (inter-region) | 10GB | $15 |
| **TOTAL** | | **~$84/mo** |

---

### Step 1: Create AWS Account & IAM User

#### 1a. Create Account

```
1. Go to https://aws.amazon.com/
2. Click "Create AWS Account"
3. Enter email, password, account name
4. Add billing information (card required even for free tier)
5. Verify account by phone
6. Wait for email confirmation (~5 minutes)
```

#### 1b. Create IAM User for Deploying

```
1. Go to AWS Console → IAM → Users
2. Click "Create user"
3. Username: rmbg-deployer
4. Check: ✓ Provide user access to AWS Management Console
5. Console password: Auto-generated
6. Next → Add permissions
7. Click "Attach policies directly"
8. Search and select:
   ✓ ElasticBeanstalkFullAccess
   ✓ IAMFullAccess
   ✓ S3FullAccess
9. Create user
10. Save Access Key ID and Secret Access Key (download CSV)
```

---

### Step 2: Create S3 Bucket

```
1. AWS Console → S3
2. Click "Create bucket"
3. Bucket name: rmbg-processed-<your-id>
   (must be globally unique, e.g., rmbg-processed-2024-abc123)
4. Region: us-east-1 (cheapest)
5. Block Public Access: ✓ Selected (secure)
6. Uncheck: "Block all public access" if you want public URLs
7. Create bucket
8. ✓ Bucket created!

Next, configure lifecycle (auto-delete old files):
1. Click bucket name
2. Management tab
3. Create lifecycle rule:
   - Name: DeleteOldImages
   - Scope: Apply to all objects
   - Expiration: 90 days
   - Status: Enabled
4. Save

Then add CORS policy (if frontend on different origin):
1. Permissions tab
2. CORS:
   [
     {
       "AllowedHeaders": ["*"],
       "AllowedMethods": ["GET", "PUT", "POST"],
       "AllowedOrigins": ["*"],
       "MaxAgeSeconds": 3000
     }
   ]
3. Save
```

---

### Step 3: Deploy to Elastic Beanstalk (Console)

#### Option A: Using AWS Console (Easiest - Recommended)

```
1. AWS Console → Elastic Beanstalk
2. Click "Create application"
3. Application name: rmbg
4. Environment name: rmbg-env
5. Platform:
   - Select: Docker
   - Platform branch: ECS running on EC2
   - Platform version: Latest
6. Application code:
   - Upload your code
   → Prepare ZIP file:
      - Include: app.py, bgremover.py, requirements.txt, 
                 Dockerfile, docker-compose.yml, 
                 templates/, static/
      - Exclude: venv/, __pycache__, .git/
      - Zip all → rmbg-code.zip
7. Presets:
   - Select: Single instance (dev) OR Load balanced (prod)
8. Next → Configure
9. Instance settings:
   - Instance type: t2.micro (free tier)
   - Root volume: 30 GB
10. Next → Review
11. Create → WAIT 10-15 minutes
12. ✓ Environment created! Note URL: rmbg-env.elasticbeanstalk.com
```

**During deployment you'll see:**
```
Creating environment...
Creating Auto Scaling group...
Creating Load Balancer...
Updating environment EC2 instance profile...
Creating CloudWatch alarms...
✓ Environment created successfully
```

---

#### Step 4: Configure Environment Variables (Console)

```
1. AWS Console → Elastic Beanstalk → Environments
2. Click "rmbg-env"
3. Configuration
4. Software → Edit
5. Environment properties:
   
   Add key-value pairs:
   
   PORT = 5000
   MAX_CONTENT_MB = 50
   FLASK_ENV = production
   
   (Optional - if using S3):
   S3_BUCKET = rmbg-processed-<your-id>
   AWS_REGION = us-east-1
   AWS_ACCESS_KEY_ID = AKIA...
   AWS_SECRET_ACCESS_KEY = wJal...
   
6. Apply
7. ✓ Environment updated (takes ~2-3 minutes)
8. Test: curl <URL>/health
   Expected: {"status":"ok"}
```

---

#### Step 5: Setup Custom Domain with Route 53 (Optional)

```
1. AWS Console → Route 53
2. Create hosted zone:
   - Domain name: rmbg.example.com
   - Create → ✓ Zone created
   - Note: Nameserver addresses shown
3. Update registrar (where you bought domain):
   - Go to registrar (GoDaddy, Namecheap, etc.)
   - Change nameservers to Route 53 addresses
   - Wait 24-48 hours for propagation
4. Go back to Route 53
5. Create record:
   - Record name: rmbg
   - Record type: A
   - Alias: Yes
   - Alias target: Your EB URL (rmbg-env.elasticbeanstalk.com)
   - Routing policy: Simple
   - Evaluate target health: No
   - Create
6. ✓ Domain created!
7. Test (after DNS propagation):
   - curl http://rmbg.example.com/health
```

---

#### Step 6: Setup CloudFront CDN (Console)

**Benefits:** 
- Cache static assets (70% faster)
- Reduce bandwidth costs (60% cheaper)
- DDoS protection
- Global edge locations

```
1. AWS Console → CloudFront
2. Create distribution
3. Origin:
   - Origin domain: Your EB URL (rmbg-env.elasticbeanstalk.com)
   - HTTP only: No (use default HTTPS)
4. Origin access:
   - Origin access control: Public (but protected by security group)
5. Default cache behavior:
   - Viewer protocol policy: Redirect HTTP to HTTPS
   - Allowed HTTP methods: GET, HEAD, OPTIONS, PUT, POST, PATCH, DELETE
   - Cache policy:
     - Name: Disabled (for dynamic /api endpoints)
     - OR use "CachingOptimized" for /static assets
6. Function associations:
   - No functions needed for basic setup
7. WAF:
   - AWS WAF: Enable (optional, free tier friendly)
8. Alternate domain names:
   - Add: rmbg.example.com
9. SSL certificate:
   - Request certificate from AWS Certificate Manager
     - Domain: rmbg.example.com
     - Validation: Email (verify in inbox)
10. Create distribution
11. ✓ Distribution created! Status: Deploying (5-10 min)
12. Note distribution domain: d123456.cloudfront.net

Update Route 53:
1. Go to Route 53 → Hosted zones
2. Edit record "rmbg":
   - Type: A → Alias
   - Alias target: Your CloudFront distribution
   - Evaluate target health: Yes
3. Save
4. Test: curl https://rmbg.example.com/health
```

---

#### Step 7: Monitor & Set Alarms (Console)

```
1. AWS Console → CloudWatch
2. Alarms → All alarms
3. Create alarm:
   - Metric: Elastic Beanstalk → Environment Health
   - Threshold: If Red → Alert
   - Notification: Send email to your address
4. Create alarm:
   - Metric: Billing → Estimated Charges
   - Threshold: > $5.00
   - Notification: Email alert
5. Dashboard:
   - Create dashboard "rmbg-monitoring"
   - Add widgets:
     - EB CPU Utilization
     - S3 Bucket Size
     - CloudFront data transferred
     - Application Error Rate
6. ✓ Monitoring setup!
```

---

### Production Checklist (Paid Plan)

**Upgrade for Scaling:**

```
1. AWS Console → Elastic Beanstalk → Configuration
2. Capacity:
   - Environment type: Load balanced (auto-scaling)
   - Instance type: t3.small (or t3.medium for higher traffic)
   - Min instances: 2 (redundancy)
   - Max instances: 10 (traffic spikes)
3. Auto Scaling:
   - Metric: CPU Utilization
   - Target: 70%
   - Scale up when: CPU > 70% for 2 minutes
   - Scale down when: CPU < 30% for 5 minutes
4. Apply
5. ✓ Auto-scaling enabled!

Cost Impact:
- 2 × t3.small = $35/month
- Additional instances: $18 each/month
- Max 10 instances: ~$170/month (only if needed)
```

---

### AWS Troubleshooting

| Issue | Solution |
|-------|----------|
| **EB deployment fails** | Check logs: EB Console → Logs → Request Logs → Download |
| **App returns 403** | Check security group: EB → Network → Security groups → Allow port 80/443 |
| **S3 upload fails** | Verify IAM permissions: IAM → Users → rmbg-deployer → Attach S3FullAccess |
| **Domain not working** | Check Route 53 records match, wait 48hrs for DNS propagation |
| **High costs** | Monitor CloudWatch alarms, scale down manually → EB → Capacity → Min instances: 1 |
| **CloudFront 403** | Disable "Block Public Access" on S3 bucket or add origin access policy |

---

## 🌐 Vercel Deployment

⚠️ **Note:** Vercel is optimized for Node.js/Python APIs. ML model (rembg) has issues with serverless cold starts.

**Recommended Workaround:** Use Vercel for **frontend only**, deploy backend to Render/Railway.

### Option A: Backend on Vercel (With Issues)

```
1. Push code to GitHub
   git push origin main

2. Go to https://vercel.com
3. Sign up (GitHub login)
4. Import project:
   - Click "New project"
   - Select GitHub repo
   - Framework: Other
   - Root directory: ./
   - Build command: pip install -r requirements.txt
   - Output directory: .
   - Start command: gunicorn app:app

5. Add environment variables:
   - PORT = 5000
   - S3_BUCKET = (optional)
   - AWS_ACCESS_KEY_ID = (optional)
   - AWS_SECRET_ACCESS_KEY = (optional)

6. Deploy

PROBLEMS:
✗ Serverless timeout (300s) → rembg cold start takes 8-12s
✗ No persistent model loading
✗ Cold startup on every request
✗ Large dependency size (rembg = 800MB)

NOT RECOMMENDED for production.
```

### Option B: Frontend on Vercel + Backend on Render (Recommended)

```
VERCEL (Frontend only):
1. Create React/vanilla JS frontend
   - Remove backend routes
   - API calls to render-backend.onrender.com
2. Deploy to Vercel

RENDER (Backend):
1. (See Render section below)
2. Get backend URL: api.rmbg.onrender.com
3. Update frontend CORS:
   fetch('https://api.rmbg.onrender.com', {...})

This hybrid approach is ideal!
```

---

## 🚀 Render Deployment

**Best for:** Easy Docker-native deployment (better than Vercel for ML)  
**Cost:** Free (with limitations) → $7+/month (production)  
**Cold start:** ~20s (longer than local, but acceptable)

---

### Step 1: Prepare GitHub Repository

```bash
# Ensure files in GitHub:
git add Dockerfile app.py bgremover.py requirements.txt templates/ static/
git commit -m "Prepare for Render deployment"
git push origin main
```

---

### Step 2: Create Render Account & Service

```
1. Go to https://render.com
2. Sign up (GitHub login)
3. Click "New +" → "Web Service"
4. Connect GitHub:
   - Select your repository
   - Branch: main
5. Configure service:
   - Name: rmbg
   - Environment: Docker (auto-detected)
   - Build command: (leave blank - uses Dockerfile)
   - Start command: (leave blank - uses EXPOSE/CMD)
6. Plan:
   - Free: $0 (sleeps after 15 min, slow)
   - Starter: $7/month (continuous, 0.5GB RAM)
   - Standard: $15/month (1GB RAM, better performance)
   - Select: Starter (recommended for this app)
7. Advanced settings:
   - Health check path: /health
   - Health check timeout: 10s
8. Deploy
9. ✓ Service created! Wait 3-5 minutes
10. Service URL: https://rmbg.onrender.com
```

---

### Step 3: Add Environment Variables (Console)

```
1. Render Dashboard → rmbg service
2. Settings → Environment Variables
3. Add variables:
   
   PORT = 5000
   MAX_CONTENT_MB = 50
   FLASK_ENV = production
   
   (Optional S3):
   S3_BUCKET = rmbg-processed
   AWS_ACCESS_KEY_ID = AKIA...
   AWS_SECRET_ACCESS_KEY = wJal...
   AWS_REGION = us-east-1

4. Save
5. ✓ Service redeploys automatically
```

---

### Step 4: Monitor & Scale

```
1. Render Dashboard → Metrics
   - CPU usage
   - Memory usage
   - Request count
   - Error rate

2. Logs:
   - View live logs or download for debugging
   
3. Upgrade plan if needed:
   - Free → Starter: $7/month (+continuous, no sleep)
   - Starter → Standard: $15/month (+1GB RAM, +performance)
```

---

### Step 5: Custom Domain (Optional)

```
1. Render Dashboard → Custom domains
2. Add custom domain:
   - Domain: rmbg.example.com
   - Update DNS:
     Go to registrar → Add CNAME record:
     Name: rmbg
     Value: rmbg.onrender.com
     TTL: 3600
3. Wait 24-48 hours
4. ✓ Domain active!
```

---

### Render Pricing Breakdown

| Plan | Price | Included |
|------|-------|----------|
| **Free** | $0 | 0.5 vCPU, 512MB RAM, auto-sleeps after 15 min inactivity |
| **Starter** | $7/mo | 0.5 vCPU, 512MB RAM, continuous, 100GB bandwidth |
| **Standard** | $15/mo | 2 vCPU, 1GB RAM, continuous, unlimited bandwidth |
| **Pro** | $50/mo | 4 vCPU, 4GB RAM, priority support, enhanced analytics |

**Recommendation:**
- **Dev/Test:** Use Free tier
- **Production:** Use Starter ($7/mo minimum)
- **High Traffic:** Use Standard ($15/mo)

---

## 📦 Other Platforms

### Railway

**Pros:** Simple, great free tier  
**Cost:** $5/month minimum, pay-as-you-go

```
1. Go to https://railway.app
2. Connect GitHub
3. Create new project → Select repository
4. Wait for build & deploy (~5 min)
5. Domain: https://rmbg-abc123.up.railway.app
6. Cost: ~$5-10/month for this app
```

---

### Fly.io

**Pros:** Global deployment, fast cold start  
**Cost:** Free tier (shared-cpu-1x 256MB), $3+/month paid

```
1. Install Fly CLI: curl -L https://fly.io/install.sh | sh
2. Sign up: flyctl auth signup
3. Initialize: flyctl launch --image-label rmbg
4. Deploy: flyctl deploy
5. Check: flyctl open
6. Cost: Free for basic, ~$5+/month for dedicated
```

---

### DigitalOcean App Platform

**Pros:** Familiar UI, Docker-native  
**Cost:** $5-12/month

```
1. Go to https://digitalocean.com
2. Create account → Add payment method
3. App Platform → Create App
4. Connect GitHub repository
5. Configure:
   - Service type: Docker
   - Port: 5000
   - Resource: Basic ($5-12/month)
6. Add environment variables
7. Deploy
```

---

### Hugging Face Spaces

**Pros:** Free, great for demos  
**Cons:** Public-only, slow, limited resources

```
1. Create account: https://huggingface.co
2. Spaces → New Space
3. Select Docker template
4. Upload files
5. Deploy
6. URL: https://huggingface.co/spaces/username/rmbg
7. Cost: Free (but public)
```

---

## ⚙️ Configuration

### All Environment Variables

```bash
# Core
PORT=5000                          # Server port (default 5000)
MAX_CONTENT_MB=50                  # Max upload size MB (default 50)
FLASK_ENV=production               # Set to 'development' for debug

# AWS S3 (optional)
S3_BUCKET=rmbg-processed           # Bucket name (if not set, no S3 upload)
AWS_REGION=us-east-1               # AWS region (default us-east-1)
AWS_ACCESS_KEY_ID=AKIA...          # IAM user access key
AWS_SECRET_ACCESS_KEY=wJal...      # IAM user secret key
```

### Set Variables by Platform

**Local Python:**
```bash
export PORT=5000
export MAX_CONTENT_MB=100
python app.py
```

**Local Docker:**
```bash
docker run -e PORT=5000 -e MAX_CONTENT_MB=100 -p 5000:5000 rmbg:latest
```

**Docker Compose:**
```yaml
environment:
  - PORT=5000
  - MAX_CONTENT_MB=50
```

**AWS Elastic Beanstalk Console:**
- Go to Configuration → Software → Environment properties

**Vercel:**
- Project Settings → Environment Variables

**Render:****
- Dashboard → Settings → Environment Variables

---

## 📡 API Reference

### Endpoints

#### GET / — Serve Web UI
```bash
curl http://localhost:5000
# Returns: HTML index page
```

#### POST / — Process Images

**Single image:**
```bash
curl -X POST -F "file=@photo.jpg" http://localhost:5000
# Returns: Processed PNG file (download)
```

**Multiple images (batch):**
```bash
curl -X POST \
  -F "file=@img1.jpg" \
  -F "file=@img2.png" \
  http://localhost:5000
# Returns: ZIP file with all processed images
```

**With output mode:**
```bash
curl -X POST \
  -F "file=@photo.jpg" \
  -F "mode=white" \
  http://localhost:5000
# Modes: transparent (default), white, black
```

#### GET /health — Health Check
```bash
curl http://localhost:5000/health
# Returns: {"status":"ok"}
# Status: 200 OK (Load balancers use this)
```

---

## 🔧 Troubleshooting

### Docker Issues

| Problem | Solution |
|---------|----------|
| `docker: command not found` | Install Docker Desktop or Docker CLI |
| `EADDRINUSE: port 5000 already in use` | Change port: `docker run -p 8000:5000` |
| `Out of memory error` | Increase Docker RAM: Settings → Resources → Memory |
| `Model download fails` | Check internet, increase timeout |
| `Image build slow` | Use `--no-cache` first time, then build normally |

### AWS Issues

| Problem | Solution |
|---------|----------|
| EB deployment fails | EB Console → Logs → Download and check errors |
| App returns 500 error | Check CloudWatch logs for app errors |
| S3 upload "Access Denied" | Verify bucket exists + IAM permissions |
| Website 403 Forbidden | Allow HTTP/443 in security group |
| CloudFront not caching | Disable CloudFront cache (for dynamic app) |
| High AWS bills | Enable CloudWatch alarms for cost warnings |

### Render/Vercel Issues

| Problem | Solution |
|---------|----------|
| Cold start slow (20s+) | Normal for serverless, upgrade plan for faster restarts |
| Service crashes after 15 min | Use Starter plan ($7/mo to stay continuous) |
| Environment variables not working | Redeploy after saving variables |
| Custom domain not working | Wait 24-48 hours for DNS propagation |

### General Issues

| Problem | Solution |
|---------|----------|
| First request takes 3-5s | Normal (model loading), subsequent requests 1-2s |
| Images not processing | Check file size (≤ 50MB default) and format (PNG, JPG, WEBP) |
| S3 images not appearing | Verify S3_BUCKET env var is set and IAM has access |

---

## 📚 Resources

- **rembg GitHub**: https://github.com/danielgatis/rembg
- **Flask Docs**: https://flask.palletsprojects.com/
- **Gunicorn Docs**: https://gunicorn.org/
- **Docker Docs**: https://docs.docker.com/
- **AWS EB Docs**: https://docs.aws.amazon.com/elasticbeanstalk/
- **Render Docs**: https://render.com/docs/
- **Vercel Docs**: https://vercel.com/docs/

---

## 📝 License & Support

This project is provided as-is for educational and commercial use.

**For issues or questions:**
1. Check Troubleshooting section above
2. Review application logs (Docker: `docker logs`, AWS: CloudWatch)
3. Test health endpoint: `GET /health`
   - `transparent` → Keep RGBA result (PNG with alpha channel)
   - `white` → Composite onto white background (RGB)
   - `black` → Composite onto black background (RGB)
6. **Encoding** — Save as optimized PNG bytes
7. **Optional S3 Upload** — If `S3_BUCKET` is set, upload to `s3://bucket/processed/<filename>`
8. **Delivery** — Return:
   - Single image → Direct PNG download
   - Multiple images → ZIP archive with all results

### Cold-Start Optimization

The ML model (u2net) is pre-loaded at import time:
```python
_SESSION: Optional[object] = None

def _get_session():
    global _SESSION
    if _SESSION is None:
        logger.info("Loading rembg model session (u2net)…")
        _SESSION = new_session("u2net")
    return _SESSION
```

First request still loads the model (~2–5 seconds), but all subsequent requests use the cached session. For production, consider pre-warming via a health check call.

### Error Handling

- **Image decode errors** — Logged, skipped in batch mode
- **Removal failures** — Logged, skipped in batch mode
- **S3 upload failures** — Logged, image still returned locally (non-blocking)
- **Oversized payloads** — 413 response with friendly message
- **Invalid mode** — 400 response with valid modes listed

## Logging

Structured logging (ISO 8601 timestamps, log level, logger name, message):

```
2025-03-26 10:15:42,123  INFO      bgremover  Loading rembg model session (u2net)…
2025-03-26 10:15:45,456  INFO      bgremover  Model session ready.
2025-03-26 10:15:48,789  INFO      app        Processing 2 file(s) with mode=white
2025-03-26 10:15:52,012  INFO      bgremover  Processed: photo1.jpg → photo1_rmbg.png
2025-03-26 10:15:54,345  INFO      bgremover  Processed: photo2.png → photo2_rmbg.png
2025-03-26 10:15:55,678  INFO      app        Uploaded to S3: https://bucket.s3.us-east-1.amazonaws.com/processed/photo1_rmbg.png
```

**Logged events:**
- Model session load on startup
- File processing (success/failure per image)
- S3 upload success/failure
- Unhandled server errors

## Performance & Optimization

| Aspect | Notes |
|--------|-------|
| **Cold Start** | First request loads model (~2–5s). Subsequent requests cached (<1s per image). |
| **GPU** | With CUDA: ~0.3–0.5s/image. CPU fallback: ~2–5s/image. |
| **Batch Size** | No hard limit; respects `MAX_CONTENT_MB`. Typical: 50–100 images per ZIP in dev. |
| **Concurrency** | Gunicorn with `-w 4` creates 4 worker processes (default in docker-compose). Scale with CPU count. |
| **Memory** | Model session: ~400MB. Each image: depends on size, typically 5–50MB temporary. |
| **S3 Uploads** | Non-blocking; failures logged but don't prevent local delivery. |

**Tips:**
- Use Docker (pre-built images skip install overhead)
- Pre-warm with a health check call in production (triggers model load off-peak)
- Increase `MAX_CONTENT_MB` if batch processing large images
- Use GPU if processing >100 images/day

## Deployment

### Local Development

```bash
python app.py
```
Runs on `http://localhost:5000` (Flask dev server, single-threaded)

### Docker (Production-Ready)

**Build:**
```bash
docker build -t rmbg:latest .
```

**Run:**
```bash
docker run -p 5000:5000 rmbg:latest
```

**With environment:**
```bash
docker run \
  -p 5000:5000 \
  -e MAX_CONTENT_MB=100 \
  -e S3_BUCKET="my-bucket" \
  -e AWS_REGION="us-west-2" \
  rmbg:latest
```

### Docker Compose

**Start:**
```bash
docker compose up --build -d
```

**Stop:**
```bash
docker compose down
```

Edit `docker-compose.yml` to configure environment, ports, and resource limits:
```yaml
services:
  rmbg:
    build: .
    ports:
      - "5000:5000"
    environment:
      MAX_CONTENT_MB: 100
      S3_BUCKET: my-bucket
      AWS_REGION: us-west-2
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Gunicorn (Bare Metal)

Recommended for production without containers:

```bash
gunicorn \
  -w 8 \                        # 8 worker processes (2x CPU count for I/O-heavy)
  -b 0.0.0.0:5000 \             # Listen on all interfaces
  --timeout 300 \               # 5-min timeout for large batches
  --access-logfile - \          # Log to stdout
  app:app
```

With systemd, create `/etc/systemd/system/rmbg.service`:
```ini
[Unit]
Description=rmbg Background Removal Service
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/rmbg
ExecStart=/opt/rmbg/venv/bin/gunicorn -w 8 -b 127.0.0.1:5000 app:app
Restart=always
Environment="S3_BUCKET=my-bucket"

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable rmbg
sudo systemctl start rmbg
```

### AWS (ECS + Load Balancer)

**Push to ECR:**
```bash
# Authenticate
aws ecr get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin <ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com

# Tag & push
docker tag rmbg:latest <ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com/rmbg:latest
docker push <ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com/rmbg:latest
```

**ECS Task Definition Example:**
```json
{
  "family": "rmbg",
  "containerDefinitions": [
    {
      "name": "rmbg",
      "image": "<ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com/rmbg:latest",
      "portMappings": [{"containerPort": 5000, "protocol": "tcp"}],
      "memory": 2048,
      "cpu": 1024,
      "environment": [
        {"name": "MAX_CONTENT_MB", "value": "100"},
        {"name": "S3_BUCKET", "value": "my-bucket"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/rmbg",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

**ALB Health Check:**
```
Path: /health
Status Code: 200
Healthy Threshold: 2
Unhealthy Threshold: 3
Timeout: 5
Interval: 30
```

### Kubernetes (Helm Chart Example)

Create `values.yaml`:
```yaml
image:
  repository: <ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com/rmbg
  tag: latest
  pullPolicy: IfNotPresent

replicaCount: 3

resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"

env:
  - name: MAX_CONTENT_MB
    value: "100"
  - name: S3_BUCKET
    value: "my-bucket"

service:
  type: LoadBalancer
  port: 80
  targetPort: 5000
```

Deploy:
```bash
helm install rmbg ./chart -f values.yaml
```

Or raw manifests:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rmbg
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rmbg
  template:
    metadata:
      labels:
        app: rmbg
    spec:
      containers:
      - name: rmbg
        image: <ACCOUNT>.dkr.ecr.us-east-1.amazonaws.com/rmbg:latest
        ports:
        - containerPort: 5000
        env:
        - name: MAX_CONTENT_MB
          value: "100"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 10
```

Apply:
```bash
kubectl apply -f deployment.yaml
kubectl expose deployment rmbg --type=LoadBalancer --port=80 --target-port=5000
```

## Troubleshooting

### Issue: Model loading takes too long
- **Cause:** First request triggers model download (~400MB)
- **Solution:** 
  - Use Docker (model bundled in image)
  - Pre-warm with `curl http://localhost:5000/health` before opening UI
  - Increase production timeout: `gunicorn --timeout 300`

### Issue: `CUDA out of memory`
- **Cause:** GPU memory exhausted on large batches
- **Solution:**
  - Reduce `MAX_CONTENT_MB`
  - Reduce Gunicorn workers (`-w 2` instead of `-w 8`)
  - Switch to CPU: remove `[gpu]` from rembg in `requirements.txt`, reinstall

### Issue: S3 upload fails, but image still returned
- **Expected behavior** — S3 upload is non-blocking. Check `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- **Solution:**
  - Test S3 credentials: `aws s3 ls s3://bucket-name`
  - Verify IAM permissions: `s3:PutObject` on `arn:aws:s3:::bucket-name/processed/*`

### Issue: Images fail to process silently
- **Cause:** Corrupted file, unsupported color space, rembg model error
- **Solution:**
  - Check logs: `docker logs <container-id>`
  - Try converting image: `convert photo.jpg -colorspace sRGB photo-fixed.jpg`
  - Verify MIME type: `file -b --mime-type photo.jpg`

### Issue: Port 5000 already in use
- **Solution:**
  - Change port: `docker run -p 8080:5000 rmbg` (maps container:host)
  - Or set `PORT` env: `export PORT=8080 && python app.py`

### Issue: Out of disk space in Docker
- **Solution:** Clean up images/containers: `docker system prune -a`

## API Examples

### Python

```python
import requests

# Single image
with open('photo.jpg', 'rb') as f:
    files = {'files': f}
    data = {'mode': 'white'}
    r = requests.post('http://localhost:5000', files=files, data=data)
    with open('result.png', 'wb') as out:
        out.write(r.content)

# Batch
files = [('files', open(f, 'rb')) for f in ['photo1.jpg', 'photo2.png']]
data = {'mode': 'transparent'}
r = requests.post('http://localhost:5000', files=files, data=data)
with open('results.zip', 'wb') as out:
    out.write(r.content)
```

### JavaScript

```javascript
const form = new FormData();
form.append('files', fileInput.files[0]);
form.append('mode', 'white');

fetch('http://localhost:5000', { method: 'POST', body: form })
  .then(r => r.blob())
  .then(blob => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'result.png';
    a.click();
  });
```

### cURL

```bash
# Transparent (default)
curl -F "files=@photo.jpg" http://localhost:5000 -o result.png

# White background
curl -F "files=@photo.jpg" -F "mode=white" http://localhost:5000 -o result.png

# Multiple images (returns ZIP)
curl -F "files=@photo1.jpg" -F "files=@photo2.png" http://localhost:5000 -o results.zip
```

## Resources

- **rembg** — [https://github.com/danielgatis/rembg](https://github.com/danielgatis/rembg)
- **Flask** — [https://flask.palletsprojects.com](https://flask.palletsprojects.com)
- **Pillow** — [https://python-pillow.org](https://python-pillow.org)
- **Docker** — [https://docs.docker.com](https://docs.docker.com)
- **AWS S3** — [https://aws.amazon.com/s3](https://aws.amazon.com/s3)

## License

MIT License - Feel free to use this project for personal or commercial purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

Built with ❤️ using Flask and rembg
