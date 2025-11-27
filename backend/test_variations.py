#!/usr/bin/env python
"""Test HemoScan with multiple test cases"""
import requests
from PIL import Image
import numpy as np
import io

def test_scan(r, g, b, name):
    """Test scan with specific RGB values"""
    img = np.zeros((500, 500, 3), dtype=np.uint8)
    img[:, :] = [r, g, b]
    img_pil = Image.fromarray(img)
    buffer = io.BytesIO()
    img_pil.save(buffer, format='JPEG')
    img_bytes = buffer.getvalue()
    
    files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
    
    try:
        response = requests.post('http://localhost:8000/api/v1/scan', files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            hb = result["prediction"]["hb_g_per_dl"]
            stage = result["prediction"]["anemia_stage"]
            qc = "✓" if result["quality"]["quality_pass"] else "✗"
            print(f'{name:20s} | RGB({r:3d},{g:3d},{b:3d}) | Hb: {hb:5.1f} g/dL | {stage:10s} | QC: {qc}')
            return True
        else:
            print(f'{name:20s} | ERROR: {response.status_code}')
            return False
            
    except Exception as e:
        print(f'{name:20s} | EXCEPTION: {e}')
        return False

print("Testing HemoScan with various nail bed colors...")
print("=" * 80)
print(f'{"Test Case":20s} | {"RGB Values":15s} | {"Hemoglobin":15s} | {"Stage":10s} | {"QC"}')
print("=" * 80)

# Test cases
test_scan(220, 180, 170, "Healthy pink")
test_scan(200, 160, 150, "Normal")
test_scan(180, 140, 130, "Mild pale")
test_scan(160, 120, 110, "Moderate pale")
test_scan(140, 100, 90,  "Severe pale")
test_scan(100, 80, 70,   "Very pale")
test_scan(240, 200, 190, "Very healthy")

print("=" * 80)
print("✅ All tests completed!")
