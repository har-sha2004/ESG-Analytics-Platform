# AI-Driven ESG Analytics Platform

A full-stack enterprise-level ESG (Environmental, Social, Governance) analytics platform with AI-powered analysis, interactive visualizations, and automated reporting.

## 🌟 Features

### Core Functionality
- **Secure Authentication**: Role-based access control (Admin/Analyst)
- **Company Management**: CRUD operations for company profiles
- **Multi-Source Data Ingestion**: PDF sustainability reports upload
- **AI/NLP Analysis**:
  - Entity extraction (organizations, locations, dates)
  - ESG topic classification (Environmental, Social, Governance)
  - Sentiment analysis
  - Greenwashing detection
  - ESG keyword extraction
- **ESG Scoring**: Automated scoring with explainability
- **Interactive Dashboard**: Real-time ESG metrics and visualizations
- **Historical Tracking**: Trend analysis and score history
- **Company Comparisons**: Multi-company ESG benchmarking

### Technology Stack

#### Frontend
- **Framework**: React 18 with Vite
- **Styling**: Vanilla CSS with modern design system
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Charts**: Chart.js (ready for integration)

#### Backend
- **Framework**: FastAPI (Python 3.10+)
- **Database**: MongoDB (NoSQL)
- **Authentication**: JWT with bcrypt
- **NLP/ML**:
  - spaCy - Entity recognition
  - HuggingFace Transformers - Sentiment analysis & classification
  - scikit-learn - ML scoring
  - pdfplumber - PDF text extraction

#### DevOps
- **Containerization**: Docker & Docker Compose
- **Web Server**: Nginx (frontend)
- **API Server**: Uvicorn (backend)

## 📋 Prerequisites

- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Docker Compose v2.0+
- 8GB+ RAM recommended
- 10GB+ free disk space

## 🚀 Quick Start

### 1. Clone or Navigate to Project Directory

```bash
cd C:\Users\ASUS\OneDrive\Desktop\ESG
```

### 2. Build and Start Services

```bash
docker-compose up --build
```

This will start:
- **MongoDB** on port 27017
- **Backend API** on port 8000
- **Frontend** on port 3000

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API Docs**: http://localhost:8000/api/docs
- **MongoDB**: mongodb://localhost:27017

### 4. Create Your First Account

1. Navigate to http://localhost:3000
2. Click "Sign up"
3. Fill in your details and select role (Admin/Analyst)
4. Login with your credentials

## 📖 User Guide

### For Admins

1. **Add Companies**:
   - Login and navigate to Companies page
   - Click "+ Add Company"
   - Enter company details (name, ticker, industry, sector)

2. **Upload ESG Reports**:
   - Select a company
   - Click "📄 Upload Report"
   - Choose PDF sustainability report
   - Enter report title

3. **Run Analysis**:
   - After uploading reports, click "🔍 Analyze ESG"
   - Wait for AI processing (may take 30-60 seconds)
   - View ESG scores and insights

### For Analysts

- View company ESG dashboards
- Analyze ESG scores and trends
- Review insights and risk alerts
- Compare companies (feature ready for implementation)

## 🏗️ Project Structure

```
ESG/
├── backend/
│   ├── database/          # MongoDB connection
│   ├── models/            # Pydantic data models
│   ├── routes/            # API endpoints
│   ├── services/          # Business logic & AI/ML
│   ├── utils/             # Authentication utilities
│   ├── main.py            # FastAPI application
│   ├── config.py          # Configuration
│   ├── requirements.txt   # Python dependencies
│   └── Dockerfile         # Backend container
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── context/       # React context (Auth)
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   ├── App.jsx        # Main app component
│   │   ├── main.jsx       # Entry point
│   │   └── index.css      # Global styles
│   ├── package.json       # Node dependencies
│   ├── vite.config.js     # Vite configuration
│   ├── nginx.conf         # Nginx configuration
│   └── Dockerfile         # Frontend container
└── docker-compose.yml     # Service orchestration
```

## 🔧 Development

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run development server
python main.py
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user

### Companies
- `GET /api/companies` - List all companies
- `POST /api/companies` - Create company (Admin only)
- `GET /api/companies/{id}` - Get company details
- `PUT /api/companies/{id}` - Update company (Admin only)
- `DELETE /api/companies/{id}` - Delete company (Admin only)

### Data Ingestion
- `POST /api/data/upload-pdf` - Upload PDF report
- `GET /api/data/documents/{company_id}` - Get company documents

### Analytics
- `POST /api/analytics/analyze/{company_id}` - Trigger ESG analysis
- `GET /api/analytics/scores/{company_id}` - Get current scores
- `GET /api/analytics/scores/{company_id}/history` - Get score history
- `GET /api/analytics/trends/{company_id}` - Get trend analysis
- `GET /api/analytics/compare` - Compare multiple companies
- `GET /api/analytics/insights/{company_id}` - Get AI insights

## 🎨 Design Features

- **Dark Mode**: Modern dark theme with vibrant accents
- **Glassmorphism**: Frosted glass effect cards
- **Smooth Animations**: Fade-in, slide-in, and hover effects
- **Responsive Design**: Mobile-first approach
- **Color-Coded Scores**: Visual ESG pillar differentiation
- **Circular Progress**: Animated score indicators

## 🔒 Security

- JWT-based authentication
- Bcrypt password hashing
- CORS protection
- Role-based access control
- Secure file upload validation
- Environment variable configuration

## 📊 ESG Scoring Algorithm

The platform calculates ESG scores based on:

1. **Topic Relevance**: How much content relates to E, S, or G topics
2. **Sentiment Analysis**: Positive/negative sentiment in ESG content
3. **Entity Extraction**: Mentions of relevant organizations and initiatives
4. **Greenwashing Detection**: Identifies vague or misleading claims
5. **Weighted Average**: Combines E (33%), S (33%), G (34%) scores

Scores range from 0-100 with ratings:
- 80-100: Excellent
- 65-79: Good
- 50-64: Average
- 35-49: Below Average
- 0-34: Poor

## 🐛 Troubleshooting

### Backend Issues

**MongoDB Connection Failed**:
```bash
# Check if MongoDB is running
docker ps | grep mongodb

# Restart MongoDB
docker-compose restart mongodb
```

**NLP Models Not Loading**:
```bash
# Rebuild backend container
docker-compose build backend
docker-compose up backend
```

### Frontend Issues

**API Connection Failed**:
- Check if backend is running on port 8000
- Verify CORS settings in `backend/config.py`
- Check browser console for errors

**Build Errors**:
```bash
# Clear node modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## 🚧 Future Enhancements

- [ ] Real-time news API integration
- [ ] Financial data API integration
- [ ] Advanced trend forecasting
- [ ] PDF report generation
- [ ] Multi-language support
- [ ] Custom ML model training
- [ ] Automated email alerts
- [ ] Export to Excel/CSV
- [ ] Advanced data visualizations (Chart.js integration)
- [ ] Company benchmarking against industry averages

## 📝 License

This project is for educational and demonstration purposes.

## 👥 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at http://localhost:8000/api/docs
3. Check Docker logs: `docker-compose logs -f`

## 🎯 Quick Test Workflow

1. **Register** as Admin
2. **Add Company** (e.g., "Tesla Inc", ticker: TSLA)
3. **Upload PDF** (any sustainability report)
4. **Run Analysis** (wait 30-60 seconds)
5. **View Dashboard** with ESG scores and insights

---

**Built with ❤️ using FastAPI, React, and MongoDB**
