# HemoScan AI - Complete Setup Guide

This guide will help you set up both the frontend and backend for the HemoScan AI application.

## Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **pip** (Python package manager)
- **Supabase account** (for database)

## Quick Start

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p models storage/scans storage/masks storage/rois storage/preprocessed storage/reports storage/gradcam logs

# Create .env file
cp .env.example .env
# Edit .env with your configuration (at minimum, set SECRET_KEY)

# Run the backend
# On Windows:
run.bat
# On Linux/Mac:
chmod +x run.sh
./run.sh

# Or directly:
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The backend will be available at `http://localhost:8000`

### 2. Frontend Setup

```bash
# Navigate to project root
cd ..

# Install dependencies
npm install

# Create .env.local file
# Copy from .env.example if it exists, or create new:
cat > .env.local << EOF
VITE_BACKEND_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_key
EOF

# Run the frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Verification

### Test Backend

1. Health check:
```bash
curl http://localhost:8000/api/v1/health
```

2. API documentation:
   - Swagger UI: http://localhost:8000/api/v1/docs
   - ReDoc: http://localhost:8000/api/v1/redoc

### Test Frontend

1. Open browser to http://localhost:3000
2. The app should load and show the home page
3. Try uploading an image to test the scan functionality

## Configuration

### Backend Environment Variables

Edit `backend/.env`:

```env
SECRET_KEY=your-secret-key-change-in-production
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Frontend Environment Variables

Edit `.env.local`:

```env
VITE_BACKEND_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
```

## Troubleshooting

### Backend Issues

**Import errors:**
- Ensure you're in the `backend` directory when running
- Check that virtual environment is activated
- Verify all dependencies are installed: `pip list`

**Port already in use:**
- Change port in `run.sh`/`run.bat` or use: `uvicorn main:app --port 8001`

**Module not found:**
- Ensure you're running from the `backend` directory
- Check that `src/` directory exists with all modules

### Frontend Issues

**Backend connection failed:**
- Verify backend is running: `curl http://localhost:8000/api/v1/health`
- Check `VITE_BACKEND_URL` in `.env.local`
- Restart dev server after changing `.env.local`

**CORS errors:**
- Check backend CORS settings in `backend/main.py`
- Verify `ALLOWED_ORIGINS` includes your frontend URL

**Image upload fails:**
- Check browser console for errors
- Verify image format (JPEG/PNG)
- Check image size (< 8MB)

## Development Workflow

1. Start backend first: `cd backend && uvicorn main:app --reload`
2. Start frontend: `npm run dev`
3. Make changes to either codebase
4. Both will auto-reload on changes

## Production Deployment

See `INTEGRATION.md` for production deployment considerations.

## Next Steps

- Train and deploy actual ML models (currently using rule-based fallbacks)
- Configure proper database for scan storage
- Set up monitoring and logging
- Configure HTTPS and security settings

