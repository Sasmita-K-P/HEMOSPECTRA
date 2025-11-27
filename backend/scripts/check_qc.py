#!/usr/bin/env python3
"""
Simple script to check QC metrics for a local image file.
Usage: python scripts/check_qc.py /path/to/image.jpg
"""
import sys
import json
from pathlib import Path
from PIL import Image
import numpy as np

# Ensure backend src is importable (script run from backend/)
from src.quality_control import QualityControl


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/check_qc.py /path/to/image.jpg")
        sys.exit(1)

    img_path = Path(sys.argv[1])
    if not img_path.exists():
        print(f"File not found: {img_path}")
        sys.exit(1)

    image = Image.open(img_path).convert('RGB')
    image_array = np.array(image)

    qc = QualityControl()
    result = qc.assess_quality(image_array)

    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
