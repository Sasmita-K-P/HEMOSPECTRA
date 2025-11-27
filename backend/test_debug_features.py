#!/usr/bin/env python
"""Debug feature extraction to understand the issue"""
import requests
from PIL import Image
import numpy as np
import io

def test_rgb(r, g, b, name):
    """Test specific RGB and show all features"""
    img = np.zeros((500, 500, 3), dtype=np.uint8)
    img[:, :] = [r, g, b]
    img_pil = Image.fromarray(img)
    buffer = io.BytesIO()
    img_pil.save(buffer, format='JPEG')
    img_bytes = buffer.getvalue()
    
    files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
    
    response = requests.post('http://localhost:8000/api/v1/scan', files=files, timeout=30)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n{name} RGB({r},{g},{b}):")
        print(f"  Hb: {result['prediction']['hb_g_per_dl']} g/dL")
        # Print all color features if available
        if 'features' in result:
            color = result['features'].get('color', {})
            print(f"  Color features: {color}")
    else:
        print(f"{name}: ERROR {response.status_code}")

print("Feature Extraction Debug")
print("=" * 70)

test_rgb(240, 200, 190, "Very Healthy")
test_rgb(200, 160, 150, "Normal")
test_rgb(160, 120, 110, "Mild Anemia")
test_rgb(120, 85, 75, "Severe Anemia")
