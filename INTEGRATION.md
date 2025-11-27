# Backend Integration Guide

This document explains how the frontend connects to the backend API for hemoglobin estimation.

## Architecture

The application consists of:
- **Frontend**: React/TypeScript app (port 3000)
- **Backend**: FastAPI Python service (port 8000)

## Setup

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Create necessary directories:
```bash
mkdir -p models storage/scans storage/masks storage/rois storage/preprocessed storage/reports storage/gradcam logs
```

6. Run the backend:
```bash
# Linux/Mac
./run.sh

# Windows
run.bat

# Or directly with uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Create `.env.local` file in the root directory:
```env
VITE_BACKEND_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_key
```

2. Install dependencies (if not already done):
```bash
npm install
```

3. Run the frontend:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Integration

### Service Layer

The frontend uses `services/backendService.ts` to communicate with the backend:

- **`analyzeNailImage(base64Image: string)`**: Sends image to backend for analysis
- **`checkBackendHealth()`**: Checks if backend is available

### Request Flow

1. User captures/uploads image in `pages/Scan.tsx`
2. Image is converted to base64 and sent to backend via `analyzeNailImage()`
3. Backend processes image through pipeline:
   - Quality Control
   - Preprocessing & Fairness
   - Segmentation
   - Feature Extraction
   - Hemoglobin Prediction
   - Explainability
4. Backend returns complete analysis results
5. Frontend converts response to `AnalysisResult` format
6. Results are displayed in `pages/ResultDetail.tsx`

### Response Format

Backend returns:
```json
{
  "scan_id": "uuid",
  "quality": { "quality_pass": true, ... },
  "preprocessing": { "tone_cluster": 1, ... },
  "segmentation": { "iou_estimate": 0.88, ... },
  "features": { "color": {...}, "texture": {...}, "vascular": {...} },
  "prediction": {
    "hb_g_per_dl": 12.5,
    "hb_ci_95": [11.6, 13.4],
    "uncertainty": 0.3,
    "anemia_stage": "Normal",
    "risk_score": 0.2
  },
  "explainability": {
    "gradcam_nail_overlay": "data:image/png;base64,...",
    "top_features": [...]
  }
}
```

Frontend converts this to `AnalysisResult` type for display.

## Error Handling

The backend may return errors in these cases:

1. **Quality Check Failed**: Image doesn't meet quality requirements
   - Frontend shows error message with retry option
   - Backend returns `quality_pass: false` with `fail_reasons`

2. **High Uncertainty**: Model confidence is too low
   - Backend returns `uncertainty_flag: "RETAKE_OR_LAB_CONFIRM"`
   - Frontend still displays result but with low confidence

3. **Backend Unavailable**: Network error or server down
   - Frontend shows helpful error message
   - Suggests checking if backend is running

## Development

### Testing Backend Connection

You can test the backend health endpoint:
```bash
curl http://localhost:8000/api/v1/health
```

### Testing Scan Endpoint

```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -F "file=@path/to/image.jpg"
```

### Viewing API Documentation

Once backend is running, visit:
- Swagger UI: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`

## Production Deployment

### Backend

1. Set proper `SECRET_KEY` in environment
2. Configure CORS origins in `main.py`
3. Use production WSGI server (e.g., gunicorn)
4. Set up HTTPS
5. Configure proper database for scan storage
6. Load trained models

### Frontend

1. Set `VITE_BACKEND_URL` to production backend URL
2. Build for production:
```bash
npm run build
```
3. Serve static files with nginx or similar

## Troubleshooting

### Backend not connecting

- Check backend is running: `curl http://localhost:8000/api/v1/health`
- Verify `VITE_BACKEND_URL` in frontend `.env.local`
- Check CORS settings in backend
- Check browser console for errors

### Image upload fails

- Check image format (JPEG/PNG)
- Check image size (< 8MB)
- Check backend logs for errors
- Verify multipart form data is being sent correctly

### Quality check always fails

- Check image resolution (minimum 512x512)
- Ensure good lighting in image
- Check for blur or motion artifacts
- Review quality thresholds in `src/quality_control.py`

