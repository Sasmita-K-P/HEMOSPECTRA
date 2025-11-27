#!/usr/bin/env python
"""Test with more realistic nail bed simulation"""
import requests
from PIL import Image
import numpy as np
import io

def create_realistic_nail(base_r, base_g, base_b):
    """Create more realistic nail bed image with texture and vessels"""
    img = np.zeros((500, 500, 3), dtype=np.uint8)
    
    # Add base color with variation
    for i in range(500):
        for j in range(500):
            var = np.random.randint(-15, 15)
            img[i, j] = [
                np.clip(base_r + var, 0, 255),
                np.clip(base_g + var, 0, 255),
                np.clip(base_b + var, 0, 255)
            ]
    
    # Add some vessel-like structures (darker lines)
    for _ in range(20):
        x = np.random.randint(0, 500)
        y = np.random.randint(0, 500)
        length = np.random.randint(20, 100)
        thickness = np.random.randint(1, 3)
        for k in range(length):
            if x + k < 500:
                for t in range(-thickness, thickness+1):
                    if 0 <= y + t < 500:
                        img[x+k, y+t] = [
                            int(img[x+k, y+t, 0] * 0.7),
                            int(img[x+k, y+t, 1] * 0.7),
                            int(img[x+k, y+t, 2] * 0.7)
                        ]
    
    return img

def test_scan(r, g, b, name):
    """Test scan with realistic nail image"""
    img = create_realistic_nail(r, g, b)
    img_pil = Image.fromarray(img)
    buffer = io.BytesIO()
    img_pil.save(buffer, format='JPEG', quality=95)
    img_bytes = buffer.getvalue()
    
    files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
    
    try:
        response = requests.post('http://localhost:8000/api/v1/scan', files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            hb = result["prediction"]["hb_g_per_dl"]
            stage = result["prediction"]["anemia_stage"]
            risk = result["prediction"]["risk_score"]
            qc = "✓" if result["quality"]["quality_pass"] else "✗"
            print(f'{name:25s} | Hb: {hb:5.1f} g/dL | {stage:10s} | Risk: {risk:.2f} | QC: {qc}')
            return hb
        else:
            print(f'{name:25s} | ERROR: {response.status_code}')
            return None
            
    except Exception as e:
        print(f'{name:25s} | EXCEPTION: {e}')
        return None

print("Testing with realistic nail bed images...")
print("=" * 85)
print(f'{"Test Case":25s} | {"Hemoglobin":15s} | {"Stage":10s} | {"Risk":10s} | {"QC"}')
print("=" * 85)

results = []

# Test cases from very healthy to severely anemic
results.append(("Very healthy (pink)", test_scan(230, 190, 180, "Very healthy (pink)")))
results.append(("Healthy", test_scan(210, 170, 160, "Healthy")))
results.append(("Normal", test_scan(190, 150, 140, "Normal")))
results.append(("Borderline", test_scan(170, 130, 120, "Borderline")))
results.append(("Mild anemia", test_scan(150, 110, 100, "Mild anemia")))
results.append(("Moderate anemia", test_scan(130, 95, 85, "Moderate anemia")))
results.append(("Severe anemia (pale)", test_scan(110, 80, 70, "Severe anemia (pale)")))

print("=" * 85)
print("\nSummary:")
valid_results = [r for r in results if r[1] is not None]
if len(valid_results) > 0:
    min_hb = min(r[1] for r in valid_results)
    max_hb = max(r[1] for r in valid_results)
    avg_hb = sum(r[1] for r in valid_results) / len(valid_results)
    print(f"Range: {min_hb:.1f} - {max_hb:.1f} g/dL")
    print(f"Average: {avg_hb:.1f} g/dL")
    print(f"Variation: {max_hb - min_hb:.1f} g/dL")
    
    if max_hb - min_hb > 3.0:
        print("✅ Good variation detected!")
    else:
        print("⚠️  Limited variation - may need calibration")
else:
    print("❌ No valid results")
