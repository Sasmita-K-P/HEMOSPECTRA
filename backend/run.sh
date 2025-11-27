#!/bin/bash
# Run script for HemoScan AI Backend

# Create necessary directories
mkdir -p models storage/scans storage/masks storage/rois storage/preprocessed storage/reports storage/gradcam logs

# Run the server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

