#!/usr/bin/env python
"""Test the HemoScan API endpoint"""
import requests
import base64
import json
from PIL import Image
import numpy as np
import io

# Create a test image (simulating nail bed)
print("Creating test image...")
img = np.zeros((500, 500, 3), dtype=np.uint8)
img[:, :] = [180, 120, 100]  # Reddish color
img_pil = Image.fromarray(img)
buffer = io.BytesIO()
img_pil.save(buffer, format='JPEG')
img_bytes = buffer.getvalue()

# Test the API
print("Testing API endpoint...")
files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}

try:
    response = requests.post('http://localhost:8000/api/v1/scan', files=files, timeout=30)
    
    if response.status_code == 200:
        result = response.json()
        print('\n✅ SCAN SUCCESSFUL!')
        print('=' * 50)
        print(f'Hemoglobin: {result["prediction"]["hb_g_per_dl"]} g/dL')
        print(f'CI 95%: {result["prediction"]["hb_ci_95"]}')
        print(f'Anemia Stage: {result["prediction"]["anemia_stage"]}')
        print(f'Risk Score: {result["prediction"]["risk_score"]:.2f}')
        print(f'Uncertainty: {result["prediction"]["uncertainty"]:.2f}')
        print(f'Quality Pass: {result["quality"]["quality_pass"]}')
        print('=' * 50)
    else:
        print(f'\n❌ ERROR: HTTP {response.status_code}')
        print(response.text)
        
except Exception as e:
    print(f'\n❌ EXCEPTION: {e}')
