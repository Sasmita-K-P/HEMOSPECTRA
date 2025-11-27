# HemoScan AI Backend

Clinical-grade hemoglobin estimation and anemia risk prediction backend API.

## Features

- **Image Quality Control**: Validates image quality before processing
- **Fairness-Aware Preprocessing**: Normalizes images across skin tones
- **Nail Bed Segmentation**: UNet-based segmentation (with CV fallback)
- **Feature Extraction**: Color, texture, and vascularity features
- **Hemoglobin Prediction**: Regression and classification with uncertainty
- **Explainability**: Grad-CAM and SHAP-like feature importance
- **Security**: PHI protection, secure scan IDs
- **Monitoring**: Prometheus metrics

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

3. Create model directories:
```bash
mkdir -p models storage/scans storage/masks storage/rois storage/preprocessed storage/reports storage/gradcam logs
```

4. Run the server:
```bash
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### POST `/api/v1/scan`
Main scan processing endpoint. Accepts:
- Multipart file upload
- Base64 encoded image in JSON body

Returns complete analysis pipeline results.

### GET `/api/v1/scan/{scan_id}`
Retrieve stored scan result by ID.

### GET `/api/v1/report/{scan_id}`
Generate PDF clinical report.

### GET `/api/v1/health`
Health check endpoint.

### GET `/api/v1/metrics`
Prometheus metrics endpoint.

## Development

The backend uses a modular architecture:
- `src/quality_control.py`: Image quality validation
- `src/preprocessing.py`: Image normalization and fairness
- `src/segmentation.py`: Nail bed segmentation
- `src/feature_extraction.py`: Feature extraction
- `src/hemoglobin_prediction.py`: Hb prediction models
- `src/explainability.py`: Model explanations
- `src/security.py`: Security and authentication
- `src/monitoring.py`: Prometheus metrics

## Model Training

Models should be trained separately and placed in the `models/` directory:
- `hb_unet_v1.0.0.h5`: UNet segmentation model
- `hb_regressor_v1.0.0.h5`: Hemoglobin regression model

Currently, the backend uses rule-based fallbacks when models are not available.

## Production Considerations

- Set proper `SECRET_KEY` in environment
- Configure CORS origins appropriately
- Use HTTPS
- Set up proper database for scan storage
- Configure logging and monitoring
- Load trained models for production use

