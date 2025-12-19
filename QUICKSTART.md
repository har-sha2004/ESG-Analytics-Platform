# Quick Start Guide - Running ESG Analytics Platform

## Prerequisites Check

Before starting, ensure you have:
- [ ] Python 3.10 or higher
- [ ] Node.js 18 or higher
- [ ] MongoDB installed OR Docker Desktop

## Option 1: Docker Deployment (Easiest - Recommended)

### Step 1: Install Docker Desktop
1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop
2. Install and restart your computer
3. Open Docker Desktop and wait for it to start

### Step 2: Start the Application
```bash
cd C:\Users\ASUS\OneDrive\Desktop\ESG
docker-compose up --build
```

### Step 3: Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/docs
- MongoDB: mongodb://localhost:27017

**That's it! Skip to "Using the Application" section below.**

---

## Option 2: Local Development (Without Docker)

### Step 1: Install MongoDB

**Option A: MongoDB Community Server**
1. Download from: https://www.mongodb.com/try/download/community
2. Install with default settings
3. MongoDB will run on port 27017

**Option B: MongoDB Atlas (Cloud)**
1. Create free account at: https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get connection string
4. Update `backend\.env` with your connection string

### Step 2: Setup Backend

```bash
# Navigate to backend
cd C:\Users\ASUS\OneDrive\Desktop\ESG\backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Start backend server
python main.py
```

Backend will run on: http://localhost:8000

### Step 3: Setup Frontend (New Terminal)

```bash
# Navigate to frontend
cd C:\Users\ASUS\OneDrive\Desktop\ESG\frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on: http://localhost:3000

---

## Using the Application

### 1. Register Your Account
1. Open http://localhost:3000
2. Click "Sign up"
3. Fill in:
   - Full Name: Your Name
   - Email: your@email.com
   - Password: (minimum 6 characters)
   - Role: Select "admin" (to create companies)
4. Click "Create Account"

### 2. Login
1. Use your email and password
2. Click "Sign In"
3. You'll be redirected to the Companies page

### 3. Add a Company
1. Click "+ Add Company" button
2. Enter company details:
   - Name: e.g., "Tesla Inc"
   - Ticker: e.g., "TSLA"
   - Industry: e.g., "Automotive"
   - Sector: e.g., "Technology"
3. Click "Add Company"

### 4. Upload ESG Report
1. Click on the company card
2. Click "📄 Upload Report"
3. Enter report title: e.g., "2023 Sustainability Report"
4. Select a PDF file (any PDF will work for testing)
5. Click "Upload"
6. Wait for processing (status will change to "completed")

### 5. Run ESG Analysis
1. Click "🔍 Analyze ESG" button
2. Wait 30-60 seconds for AI processing
3. View results:
   - ESG Scores (Environmental, Social, Governance, Overall)
   - Strengths and Concerns
   - Risk Alerts
   - Key Insights

---

## Troubleshooting

### Backend Issues

**Error: "MongoDB connection failed"**
- Make sure MongoDB is running
- Check connection string in `backend\.env`
- Default: `MONGODB_URL=mongodb://localhost:27017`

**Error: "Module not found"**
```bash
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

**Error: "spaCy model not found"**
```bash
python -m spacy download en_core_web_sm
```

### Frontend Issues

**Error: "Cannot connect to backend"**
- Make sure backend is running on port 8000
- Check `frontend\vite.config.js` proxy settings

**Error: "npm install fails"**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Docker Issues

**Error: "Docker daemon not running"**
- Open Docker Desktop
- Wait for it to fully start
- Try again

**Error: "Port already in use"**
- Stop any services using ports 3000, 8000, or 27017
- Or change ports in `docker-compose.yml`

---

## Quick Commands Reference

### Docker
```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild and start
docker-compose up --build

# Remove all containers and volumes
docker-compose down -v
```

### Backend (Local)
```bash
cd backend
.\venv\Scripts\activate
python main.py
```

### Frontend (Local)
```bash
cd frontend
npm run dev
```

---

## Next Steps

Once running:
1. ✅ Register and login
2. ✅ Add companies
3. ✅ Upload PDF reports
4. ✅ Run ESG analysis
5. ✅ Explore dashboard and insights

For detailed documentation, see `README.md`
