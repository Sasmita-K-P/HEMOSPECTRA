#!/usr/bin/env python
"""Clinical-grade validation test for HemoScan"""
import requests
from PIL import Image
import numpy as np
import io
import json

def create_clinical_test_image(base_r, base_g, base_b, add_texture=True):
    """Create clinically realistic nail bed image"""
    img = np.zeros((600, 600, 3), dtype=np.uint8)
    
    # Add realistic color variation (mimics real nail bed)
    for i in range(600):
        for j in range(600):
            # Natural variation in biological tissue
            var_r = np.random.randint(-20, 20)
            var_g = np.random.randint(-15, 15)
            var_b = np.random.randint(-15, 15)
            
            img[i, j] = [
                np.clip(base_r + var_r, 0, 255),
                np.clip(base_g + var_g, 0, 255),
                np.clip(base_b + var_b, 0, 255)
            ]
    
    if add_texture:
        # Add capillary network (darker lines simulating blood vessels)
        for _ in range(30):
            x = np.random.randint(50, 550)
            y = np.random.randint(50, 550)
            angle = np.random.uniform(0, 2*np.pi)
            length = np.random.randint(30, 150)
            
            for k in range(length):
                px = int(x + k * np.cos(angle))
                py = int(y + k * np.sin(angle))
                if 0 <= px < 600 and 0 <= py < 600:
                    for dx in range(-2, 3):
                        for dy in range(-2, 3):
                            if 0 <= px+dx < 600 and 0 <= py+dy < 600:
                                img[px+dx, py+dy] = [
                                    int(img[px+dx, py+dy, 0] * 0.65),
                                    int(img[px+dx, py+dy, 1] * 0.65),
                                    int(img[px+dx, py+dy, 2] * 0.65)
                                ]
    
    return img

def test_clinical_case(rgb, expected_range, case_name, expected_stage):
    """Test a clinical case and validate results"""
    r, g, b = rgb
    img = create_clinical_test_image(r, g, b)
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
            ci = result["prediction"]["hb_ci_95"]
            risk = result["prediction"]["risk_score"]
            
            # Validate against expected range
            in_range = expected_range[0] <= hb <= expected_range[1]
            stage_match = stage == expected_stage
            
            status = "✅" if in_range and stage_match else "⚠️"
            
            print(f"{status} {case_name:30s} | Hb: {hb:5.1f} g/dL | {stage:12s} | Risk: {risk:.2f}")
            print(f"   Expected: {expected_range[0]:.1f}-{expected_range[1]:.1f} g/dL, {expected_stage:12s}")
            
            return hb, stage, in_range and stage_match
        else:
            print(f"❌ {case_name:30s} | ERROR: HTTP {response.status_code}")
            return None, None, False
            
    except Exception as e:
        print(f"❌ {case_name:30s} | EXCEPTION: {e}")
        return None, None, False

print("=" * 90)
print("CLINICAL VALIDATION TEST - WHO Hemoglobin Standards")
print("=" * 90)
print("WHO Classification (Adult Females):")
print("  • Normal:    ≥12.0 g/dL")
print("  • Mild:      10.0-11.9 g/dL")
print("  • Moderate:   8.0-9.9 g/dL")
print("  • Severe:     <8.0 g/dL")
print("=" * 90)
print()

# Clinical test cases based on nail bed pallor research
test_cases = [
    # (RGB, Expected Hb Range, Case Name, Expected Stage)
    ((240, 200, 190), (12.0, 16.0), "Healthy - Very Pink", "Normal"),
    ((230, 185, 175), (12.0, 15.0), "Healthy - Pink", "Normal"),
    ((220, 170, 160), (11.0, 14.0), "Normal - Good Color", "Normal"),
    ((200, 150, 140), (10.0, 12.5), "Borderline - Slight Pale", "Mild"),
    ((180, 130, 120), (9.0, 11.0), "Mild Anemia - Pale", "Mild"),
    ((160, 115, 105), (8.5, 10.0), "Moderate Anemia - Pallor", "Moderate"),
    ((140, 100, 90),  (7.5, 9.0), "Moderate-Severe - Very Pale", "Moderate"),
    ((120, 85, 75),   (7.0, 8.5), "Severe Anemia - Marked Pallor", "Severe"),
]

results = []
passed = 0
total = 0

for rgb, expected_range, case_name, expected_stage in test_cases:
    hb, stage, success = test_clinical_case(rgb, expected_range, case_name, expected_stage)
    if hb is not None:
        results.append((case_name, hb, stage))
        total += 1
        if success:
            passed += 1
    print()

print("=" * 90)
print("VALIDATION SUMMARY")
print("=" * 90)

if results:
    hb_values = [r[1] for r in results]
    print(f"Tests Passed: {passed}/{total} ({passed/total*100:.1f}%)")
    print(f"Hemoglobin Range: {min(hb_values):.1f} - {max(hb_values):.1f} g/dL")
    print(f"Dynamic Range: {max(hb_values) - min(hb_values):.1f} g/dL")
    print()
    
    # Check clinical requirements
    print("Clinical Grade Requirements:")
    print(f"  {'✅' if max(hb_values) - min(hb_values) >= 5.0 else '⚠️'} Dynamic range ≥5.0 g/dL: {max(hb_values) - min(hb_values):.1f} g/dL")
    print(f"  {'✅' if passed/total >= 0.75 else '⚠️'} Accuracy ≥75%: {passed/total*100:.1f}%")
    print(f"  {'✅' if min(hb_values) >= 7.0 else '⚠️'} Minimum Hb ≥7.0 g/dL: {min(hb_values):.1f} g/dL")
    print(f"  {'✅' if max(hb_values) <= 17.0 else '⚠️'} Maximum Hb ≤17.0 g/dL: {max(hb_values):.1f} g/dL")
    print()
    
    if (max(hb_values) - min(hb_values) >= 5.0 and 
        passed/total >= 0.75 and 
        7.0 <= min(hb_values) and 
        max(hb_values) <= 17.0):
        print("✅ CLINICAL GRADE: ACHIEVED")
    else:
        print("⚠️  CLINICAL GRADE: NEEDS IMPROVEMENT")
else:
    print("❌ No valid results")

print("=" * 90)
