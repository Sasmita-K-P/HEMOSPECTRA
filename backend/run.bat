@echo off
REM Run script for HemoScan AI Backend (Windows)

REM Create necessary directories
if not exist models mkdir models
if not exist storage\scans mkdir storage\scans
if not exist storage\masks mkdir storage\masks
if not exist storage\rois mkdir storage\rois
if not exist storage\preprocessed mkdir storage\preprocessed
if not exist storage\reports mkdir storage\reports
if not exist storage\gradcam mkdir storage\gradcam
if not exist logs mkdir logs

REM Run the server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

