<div align="center">
<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />
</div>

# HemoScan AI - Clinical Hemoglobin Estimation

Clinical-grade, camera-based hemoglobin estimation and anemia risk prediction system using nail-bed images.

## Architecture

- **Frontend**: React/TypeScript application (port 3000)
- **Backend**: FastAPI Python service (port 8000) with comprehensive medical imaging pipeline

## Quick Start

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
mkdir -p models storage/scans storage/masks storage/rois storage/preprocessed storage/reports storage/gradcam logs
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup

```bash
npm install
# Create .env.local with:
# VITE_BACKEND_URL=http://localhost:8000
# VITE_SUPABASE_URL=your_supabase_url
# VITE_SUPABASE_ANON_KEY=your_supabase_key
npm run dev
```

For detailed setup instructions, see [SETUP.md](SETUP.md)

## Features

### Backend Pipeline

1. **Quality Control**: Validates image quality (sharpness, brightness, contrast)
2. **Preprocessing**: Fairness-aware normalization across skin tones
3. **Segmentation**: UNet-based nail bed isolation
4. **Feature Extraction**: Color, texture, and vascularity features
5. **Hemoglobin Prediction**: Regression with uncertainty estimation
6. **Explainability**: Grad-CAM and SHAP-like feature importance

### Frontend

- Camera capture and image upload
- Real-time processing status
- Results visualization with confidence intervals
- Clinical report generation
- History tracking with Supabase

## Environment / Supabase setup

- **Create env file**: Copy `.env.example` to `.env.local` at the project root and fill the values.

- **Required values**:
   - `VITE_SUPABASE_URL` : your Supabase project URL (e.g. `https://xxxxx.supabase.co`)
   - `VITE_SUPABASE_ANON_KEY` : your Supabase anon/public key

- **Start/Restart**: After creating or updating `.env.local`, restart the dev server (`npm run dev`). Vite only picks up env changes on restart.

## Connecting the DB

- The project uses `services/supabase.ts` which reads `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` from Vite envs and creates a client with `@supabase/supabase-js`.
- To get Supabase credentials:
   1. Go to your Supabase dashboard
   2. Open Project Settings → API
   3. Copy the `Project URL` and the `anon` key under `API keys`

If you prefer environment variable names without the `VITE_` prefix for server code, add them to a separate server-side env (not committed) and adapt the code accordingly.
