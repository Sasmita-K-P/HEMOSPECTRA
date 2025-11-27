"""
Feature Extraction Module
Extracts color, texture, and vascularity features from nail ROI
"""

import logging
import numpy as np
import cv2
from typing import Dict
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern
from scipy import ndimage
from scipy.fft import fft2, fftshift

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """Extract interpretable features from nail bed ROI"""

    def __init__(self):
        self.lbp_radius = 3
        self.lbp_n_points = 24

    def extract(self, roi: np.ndarray, mask: np.ndarray) -> Dict:
        """
        Extract comprehensive feature set

        Args:
            roi: Nail bed ROI image
            mask: Binary mask (resized to match ROI if needed)

        Returns:
            Dictionary with color, texture, and vascular features
        """
        # Ensure mask matches ROI size
        if mask.shape[:2] != roi.shape[:2]:
            mask = cv2.resize(
                mask, (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_NEAREST
            )

        # Apply mask to ROI
        masked_roi = roi.copy()
        if len(mask.shape) == 2:
            mask_3d = np.stack([mask, mask, mask], axis=-1)
        else:
            mask_3d = mask
        masked_roi = masked_roi * mask_3d

        # Extract features
        color_features = self._extract_color_features(masked_roi, mask)
        texture_features = self._extract_texture_features(masked_roi, mask)
        vascular_features = self._extract_vascular_features(masked_roi, mask)

        return {
            "color": color_features,
            "texture": texture_features,
            "vascular": vascular_features,
        }

    def _extract_color_features(self, roi: np.ndarray, mask: np.ndarray) -> Dict:
        """Extract color-based features"""
        # Convert to different color spaces
        rgb = roi
        
        # DEBUG: Print what we're receiving
        if rgb.size > 0:
            sample_pixel = rgb[rgb.shape[0]//2, rgb.shape[1]//2]
            logger.debug(f"Feature extraction received pixel sample: R={sample_pixel[0]}, G={sample_pixel[1]}, B={sample_pixel[2]}")
        
        lab = cv2.cvtColor(roi, cv2.COLOR_RGB2LAB)
        hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)

        # Apply mask
        mask_bool = mask > 0.5
        if len(mask_bool.shape) == 2:
            mask_bool = np.stack([mask_bool] * 3, axis=-1)

        # RGB features
        r = rgb[:, :, 0][mask_bool[:, :, 0]]
        g = rgb[:, :, 1][mask_bool[:, :, 0]]
        b = rgb[:, :, 2][mask_bool[:, :, 0]]

        mean_r = np.mean(r) if len(r) > 0 else 0
        mean_g = np.mean(g) if len(g) > 0 else 0
        mean_b = np.mean(b) if len(b) > 0 else 0
        std_r = np.std(r) if len(r) > 0 else 0
        std_g = np.std(g) if len(g) > 0 else 0
        std_b = np.std(b) if len(b) > 0 else 0

        # LAB features
        l_ch = lab[:, :, 0][mask_bool[:, :, 0]]
        a_ch = lab[:, :, 1][mask_bool[:, :, 0]]
        b_ch = lab[:, :, 2][mask_bool[:, :, 0]]

        mean_l = np.mean(l_ch) if len(l_ch) > 0 else 0
        mean_a = np.mean(a_ch) if len(a_ch) > 0 else 0
        mean_b_lab = np.mean(b_ch) if len(b_ch) > 0 else 0

        # HSV features
        h = hsv[:, :, 0][mask_bool[:, :, 0]]
        s = hsv[:, :, 1][mask_bool[:, :, 0]]
        v = hsv[:, :, 2][mask_bool[:, :, 0]]

        mean_h = np.mean(h) if len(h) > 0 else 0
        mean_s = np.mean(s) if len(s) > 0 else 0
        mean_v = np.mean(v) if len(v) > 0 else 0

        # Color ratios (important for hemoglobin estimation)
        # Add epsilon and clamp to prevent extreme values
        ratio_r_g = mean_r / (mean_g + 1e-6)
        ratio_r_b = mean_r / (mean_b + 1e-6)
        ratio_a_l = mean_a / (mean_l + 1e-6)

        # Clamp ratios to reasonable ranges to prevent astronomical values
        ratio_r_g = np.clip(ratio_r_g, 0.1, 10.0)
        ratio_r_b = np.clip(ratio_r_b, 0.1, 10.0)
        ratio_a_l = np.clip(ratio_a_l, 0.0, 2.0)

        # Validate all values are finite
        if not np.isfinite(ratio_r_g):
            ratio_r_g = 1.0
        if not np.isfinite(ratio_r_b):
            ratio_r_b = 1.0
        if not np.isfinite(ratio_a_l):
            ratio_a_l = 0.7

        # Zone analysis (distal vs proximal, if applicable)
        h_roi, w_roi = roi.shape[:2]
        distal_region = roi[: h_roi // 2, :]
        proximal_region = roi[h_roi // 2 :, :]

        distal_mask = mask[: h_roi // 2, :] > 0.5
        proximal_mask = mask[h_roi // 2 :, :] > 0.5

        if np.sum(distal_mask) > 0 and np.sum(proximal_mask) > 0:
            distal_r = np.mean(distal_region[:, :, 0][distal_mask])
            proximal_r = np.mean(proximal_region[:, :, 0][proximal_mask])
            distal_proximal_ratio = distal_r / (proximal_r + 1e-6)
        else:
            distal_proximal_ratio = 1.0

        return {
            "mean_R": float(mean_r),
            "mean_G": float(mean_g),
            "mean_B": float(mean_b),
            "std_R": float(std_r),
            "std_G": float(std_g),
            "std_B": float(std_b),
            "mean_L": float(mean_l),
            "mean_a": float(mean_a),
            "mean_b": float(mean_b_lab),
            "mean_H": float(mean_h),
            "mean_S": float(mean_s),
            "mean_V": float(mean_v),
            "ratio_R_G": float(ratio_r_g),
            "ratio_R_B": float(ratio_r_b),
            "ratio_a_L": float(ratio_a_l),
            "distal_proximal_ratio": float(distal_proximal_ratio),
        }

    def _extract_texture_features(self, roi: np.ndarray, mask: np.ndarray) -> Dict:
        """Extract texture features using GLCM, LBP, and FFT"""
        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
        mask_bool = (mask > 0.5).astype(np.uint8)

        # Apply mask
        masked_gray = gray * mask_bool

        # GLCM (Gray Level Co-occurrence Matrix)
        glcm_features = self._compute_glcm(masked_gray, mask_bool)

        # LBP (Local Binary Patterns)
        lbp_features = self._compute_lbp(masked_gray, mask_bool)

        # FFT spectrum statistics
        fft_features = self._compute_fft_features(masked_gray, mask_bool)

        return {**glcm_features, **lbp_features, **fft_features}

    def _compute_glcm(self, gray: np.ndarray, mask: np.ndarray) -> Dict:
        """Compute GLCM statistics"""
        try:
            # Quantize to reduce levels for GLCM
            quantized = (gray / 4).astype(np.uint8)  # 64 levels

            # Compute GLCM
            distances = [1]
            angles = [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4]

            glcm = graycomatrix(
                quantized,
                distances=distances,
                angles=angles,
                levels=64,
                symmetric=True,
                normed=True,
            )

            # Compute properties
            contrast = np.mean(graycoprops(glcm, "contrast"))
            homogeneity = np.mean(graycoprops(glcm, "homogeneity"))
            energy = np.mean(graycoprops(glcm, "energy"))
            correlation = np.mean(graycoprops(glcm, "correlation"))

            return {
                "glcm_contrast": float(contrast),
                "glcm_homogeneity": float(homogeneity),
                "glcm_energy": float(energy),
                "glcm_correlation": float(correlation),
            }
        except Exception as e:
            logger.warning(f"GLCM computation failed: {e}")
            return {
                "glcm_contrast": 0.0,
                "glcm_homogeneity": 0.0,
                "glcm_energy": 0.0,
                "glcm_correlation": 0.0,
            }

    def _compute_lbp(self, gray: np.ndarray, mask: np.ndarray) -> Dict:
        """Compute Local Binary Pattern features"""
        try:
            # Compute LBP
            lbp = local_binary_pattern(
                gray, self.lbp_n_points, self.lbp_radius, method="uniform"
            )

            # Apply mask
            mask_bool = mask > 0
            lbp_masked = lbp[mask_bool]

            if len(lbp_masked) > 0:
                # Compute histogram
                hist, _ = np.histogram(
                    lbp_masked,
                    bins=self.lbp_n_points + 2,
                    range=(0, self.lbp_n_points + 2),
                )
                hist = hist.astype(float)
                hist /= hist.sum() + 1e-6

                # Uniformity (entropy)
                entropy = -np.sum(hist * np.log(hist + 1e-6))
                uniformity = 1.0 / (1.0 + entropy)
            else:
                uniformity = 0.0

            return {"lbp_uniformity": float(uniformity)}
        except Exception as e:
            logger.warning(f"LBP computation failed: {e}")
            return {"lbp_uniformity": 0.0}

    def _compute_fft_features(self, gray: np.ndarray, mask: np.ndarray) -> Dict:
        """Compute FFT spectrum statistics"""
        try:
            # Apply mask
            masked_gray = gray * mask

            # Compute FFT
            f_transform = fft2(masked_gray)
            f_shift = fftshift(f_transform)
            magnitude_spectrum = np.abs(f_shift)

            # Compute statistics
            mean_power = np.mean(magnitude_spectrum)

            # High-frequency energy (edges, texture)
            h, w = magnitude_spectrum.shape
            center_h, center_w = h // 2, w // 2
            radius = min(h, w) // 4

            # Create high-frequency mask (outside center circle)
            y, x = np.ogrid[:h, :w]
            mask_hf = ((x - center_w) ** 2 + (y - center_h) ** 2) > radius**2
            high_freq_power = np.mean(magnitude_spectrum[mask_hf])

            return {
                "fft_mean_power": float(mean_power),
                "fft_highfreq_power": float(high_freq_power),
            }
        except Exception as e:
            logger.warning(f"FFT computation failed: {e}")
            return {"fft_mean_power": 0.0, "fft_highfreq_power": 0.0}

    def _extract_vascular_features(self, roi: np.ndarray, mask: np.ndarray) -> Dict:
        """Extract vascularity features"""
        # Enhance green channel (good for vascular structures)
        green = roi[:, :, 1]
        mask_bool = (mask > 0.5).astype(np.uint8)

        # Apply Frangi vesselness filter (simplified version)
        vesselness = self._frangi_vesselness(green, mask_bool)

        # Threshold vesselness
        threshold = (
            np.percentile(vesselness[mask_bool > 0], 75) if np.sum(mask_bool) > 0 else 0
        )
        vessel_mask = (vesselness > threshold).astype(np.uint8) * mask_bool

        # Compute vessel density
        vessel_pixels = np.sum(vessel_mask > 0)
        total_pixels = np.sum(mask_bool > 0)
        vessel_density = vessel_pixels / (total_pixels + 1e-6)

        # Compute average vessel thickness (simplified)
        if vessel_pixels > 0:
            # Use skeletonization to estimate thickness
            skeleton = self._skeletonize_vessels(vessel_mask)
            skeleton_length = np.sum(skeleton > 0)
            mean_thickness = (
                vessel_pixels / (skeleton_length + 1e-6) if skeleton_length > 0 else 1.0
            )
        else:
            mean_thickness = 0.0

        # Compute orientation entropy (directional variance)
        orientation_entropy = self._compute_orientation_entropy(green, vessel_mask)

        return {
            "vessel_density": float(vessel_density),
            "mean_thickness": float(mean_thickness),
            "orientation_entropy": float(orientation_entropy),
        }

    def _frangi_vesselness(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Simplified Frangi vesselness filter"""
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(image, (5, 5), 1.0)

        # Compute gradients
        grad_x = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)

        # Compute Hessian (simplified)
        grad_xx = cv2.Sobel(grad_x, cv2.CV_64F, 1, 0, ksize=3)
        grad_yy = cv2.Sobel(grad_y, cv2.CV_64F, 0, 1, ksize=3)
        grad_xy = cv2.Sobel(grad_x, cv2.CV_64F, 0, 1, ksize=3)

        # Simplified vesselness (based on second derivative)
        vesselness = np.abs(grad_xx + grad_yy)
        vesselness = vesselness * mask.astype(float)

        # Normalize
        if np.max(vesselness) > 0:
            vesselness = vesselness / np.max(vesselness) * 255

        return vesselness

    def _skeletonize_vessels(self, vessel_mask: np.ndarray) -> np.ndarray:
        """Skeletonize vessel mask to estimate thickness"""
        try:
            from skimage.morphology import skeletonize

            skeleton = skeletonize(vessel_mask > 0)
            return skeleton.astype(np.uint8) * 255
        except:
            # Fallback: use distance transform
            dist = cv2.distanceTransform(vessel_mask, cv2.DIST_L2, 5)
            skeleton = (dist > np.max(dist) * 0.5).astype(np.uint8) * 255
            return skeleton

    def _compute_orientation_entropy(
        self, image: np.ndarray, vessel_mask: np.ndarray
    ) -> float:
        """Compute orientation entropy of vessels"""
        try:
            # Compute gradients
            grad_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)

            # Compute orientations
            orientations = np.arctan2(grad_y, grad_x)

            # Apply vessel mask
            orientations_masked = orientations[vessel_mask > 0]

            if len(orientations_masked) > 0:
                # Compute histogram
                hist, _ = np.histogram(
                    orientations_masked, bins=36, range=(-np.pi, np.pi)
                )
                hist = hist.astype(float)
                hist /= hist.sum() + 1e-6

                # Compute entropy
                entropy = -np.sum(hist * np.log(hist + 1e-6))
                return float(entropy)
            else:
                return 0.0
        except Exception as e:
            logger.warning(f"Orientation entropy computation failed: {e}")
            return 0.0
