"""
Image Preprocessing Module
Handles normalization, fairness, and illumination correction
"""

import logging
import numpy as np
import cv2
from typing import Tuple, Dict
from sklearn.cluster import KMeans

logger = logging.getLogger(__name__)


class Preprocessor:
    """Image preprocessing with fairness considerations"""
    
    def __init__(self):
        self.target_size = (512, 512)
        self.n_tone_clusters = 6  # Fitzpatrick scale approximation
    
    def process(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Process image with normalization and fairness adjustments
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Tuple of (preprocessed_image, report_dict)
        """
        # 1. Geometric standardization
        processed = self._geometric_standardization(image)
        
        # 2. Illumination & color normalization
        processed = self._illumination_normalization(processed)
        
        # 3. Glare handling
        glare_mask, glare_coverage = self._detect_glare(processed)
        if glare_coverage > 0.05:  # If more than 5% glare
            processed = self._inpaint_glare(processed, glare_mask)
        
        # 4. Skin tone fairness
        tone_cluster, lab_mean, scaling_factor = self._fairness_normalization(processed)
        
        report = {
            "tone_cluster": int(tone_cluster),
            "lab_mean": [float(x) for x in lab_mean],
            "scaling_factor": float(scaling_factor),
            "glare_mask_coverage": float(glare_coverage)
        }
        
        return processed, report
    
    def _geometric_standardization(self, image: np.ndarray) -> np.ndarray:
        """Center crop and resize to target size"""
        h, w = image.shape[:2]
        
        # Center crop to square
        size = min(h, w)
        start_h = (h - size) // 2
        start_w = (w - size) // 2
        cropped = image[start_h:start_h+size, start_w:start_w+size]
        
        # Resize to target size
        resized = cv2.resize(cropped, self.target_size, interpolation=cv2.INTER_LINEAR)
        
        return resized
    
    def _illumination_normalization(self, image: np.ndarray) -> np.ndarray:
        """Normalize illumination and color"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)
        
        # Auto white balance / gray-world correction
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_normalized = clahe.apply(l_channel)
        
        # Optional: Reinhard color normalization
        # For now, we'll use simpler approach
        
        # Reconstruct LAB
        lab_normalized = cv2.merge([l_normalized, a_channel, b_channel])
        
        # Convert back to RGB
        rgb_normalized = cv2.cvtColor(lab_normalized, cv2.COLOR_LAB2RGB)
        
        return rgb_normalized
    
    def _detect_glare(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """Detect specular highlights/glare"""
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        
        # Glare: high value (brightness) and low saturation
        glare_mask = (v > 240) & (s < 30)
        glare_mask = glare_mask.astype(np.uint8) * 255
        
        # Calculate coverage
        coverage = np.sum(glare_mask > 0) / glare_mask.size
        
        return glare_mask, coverage
    
    def _inpaint_glare(self, image: np.ndarray, glare_mask: np.ndarray) -> np.ndarray:
        """Inpaint glare regions"""
        # Use inpainting to fill glare regions
        inpainted = cv2.inpaint(image, glare_mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
        return inpainted
    
    def _fairness_normalization(self, image: np.ndarray) -> Tuple[int, np.ndarray, float]:
        """
        Apply skin tone fairness normalization
        
        Returns:
            Tuple of (tone_cluster, lab_mean, scaling_factor)
        """
        # Convert to LAB
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)
        
        # Sample skin regions (assume center region contains skin)
        h, w = l_channel.shape
        center_region = l_channel[h//4:3*h//4, w//4:3*w//4]
        
        # Compute LAB mean
        lab_mean = [
            np.mean(l_channel),
            np.mean(a_channel),
            np.mean(b_channel)
        ]
        
        # Determine tone cluster using KMeans on L* values
        l_values = center_region.flatten().reshape(-1, 1)
        if len(l_values) > self.n_tone_clusters:
            kmeans = KMeans(n_clusters=self.n_tone_clusters, random_state=42, n_init=10)
            kmeans.fit(l_values)
            tone_cluster = int(kmeans.predict([[lab_mean[0]]])[0]) + 1
        else:
            # Fallback: assign based on L* value
            tone_cluster = min(int(lab_mean[0] / 40) + 1, self.n_tone_clusters)
        
        # Apply tone-aware scaling
        # Darker skin tones (lower L*) get higher scaling to normalize range
        # This ensures comparable luminance ranges without erasing clinical differences
        base_l = 128.0  # Middle of L* range (0-255)
        scaling_factor = 1.0 + (base_l - lab_mean[0]) / 500.0
        scaling_factor = np.clip(scaling_factor, 0.85, 1.15)  # Limit scaling
        
        # Apply scaling to L channel
        l_scaled = np.clip(l_channel * scaling_factor, 0, 255).astype(np.uint8)
        
        # Reconstruct LAB and convert back
        lab_scaled = cv2.merge([l_scaled, a_channel, b_channel])
        image_scaled = cv2.cvtColor(lab_scaled, cv2.COLOR_LAB2RGB)
        
        return tone_cluster, np.array(lab_mean), scaling_factor

