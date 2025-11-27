"""
Image Quality Control Module
Validates image quality before processing
"""

import logging
import os
import numpy as np
import cv2
from typing import Dict, List

logger = logging.getLogger(__name__)


class QualityControl:
    """Quality control for nail bed images"""

    def __init__(self):
        # Allow tuning via environment variables for easier debugging
        self.min_resolution = (
            int(os.getenv("QC_MIN_RES_H", 512)),
            int(os.getenv("QC_MIN_RES_W", 512)),
        )
        self.max_size_mb = float(os.getenv("QC_MAX_SIZE_MB", 8))
        # Relaxed defaults to avoid false positives on reasonable smartphone images
        self.sharpness_threshold = float(os.getenv("QC_SHARPNESS_THRESHOLD", 30.0))
        self.brightness_min = float(os.getenv("QC_BRIGHTNESS_MIN", 25.0))
        self.brightness_max = float(os.getenv("QC_BRIGHTNESS_MAX", 235.0))
        self.contrast_min = float(os.getenv("QC_CONTRAST_MIN", 8.0))
        self.motion_blur_variance_threshold = float(
            os.getenv("QC_MOTION_VAR_THRESHOLD", 5.0)
        )
        self.saturation_ratio_threshold = float(
            os.getenv("QC_SAT_RATIO_THRESHOLD", 0.5)
        )

    def assess_quality(self, image: np.ndarray) -> Dict:
        """
        Assess image quality and return QC report

        Args:
            image: Input image as numpy array

        Returns:
            Dictionary with quality metrics and pass/fail status
        """
        fail_reasons = []

        # Check resolution
        h, w = image.shape[:2]
        if h < self.min_resolution[0] or w < self.min_resolution[1]:
            fail_reasons.append(
                f"Image too small: {w}x{h}, minimum {self.min_resolution[0]}x{self.min_resolution[1]}"
            )

        # Convert to grayscale for analysis
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()

        # Calculate sharpness (variance of Laplacian)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        sharpness = laplacian.var()
        if sharpness < self.sharpness_threshold:
            fail_reasons.append(
                f"Image too blurry (sharpness: {sharpness:.2f}, threshold: {self.sharpness_threshold})"
            )

        # Calculate brightness (mean grayscale)
        brightness = np.mean(gray)

        if brightness < self.brightness_min:
            fail_reasons.append(
                f"Image too dark (brightness: {brightness:.2f}, minimum: {self.brightness_min})"
            )
        elif brightness > self.brightness_max:
            fail_reasons.append(
                f"Image too bright (brightness: {brightness:.2f}, maximum: {self.brightness_max})"
            )

        # Calculate contrast (standard deviation)
        contrast = np.std(gray)

        if contrast < self.contrast_min:
            fail_reasons.append(
                f"Image contrast too low (contrast: {contrast:.2f}, minimum: {self.contrast_min})"
            )

        # Check for motion blur (directional blur detection)
        motion_blur_detected = self._detect_motion_blur(gray)
        if motion_blur_detected:
            fail_reasons.append("Motion blur detected - please keep finger still")

        # Check for saturation
        if len(image.shape) == 3:
            saturation_ok, sat_ratio = self._check_saturation(image)
            if not saturation_ok:
                fail_reasons.append(
                    f"Image appears over-saturated (sat_ratio: {sat_ratio:.3f}, threshold: {self.saturation_ratio_threshold})"
                )

        quality_pass = len(fail_reasons) == 0

        # Log computed metrics for debugging (will help tune thresholds)
        logger.debug(
            "QC metrics - sharpness: %.2f, brightness: %.2f, contrast: %.2f, motion_blur: %s, fail_reasons: %s",
            sharpness,
            brightness,
            contrast,
            motion_blur_detected,
            fail_reasons,
        )

        return {
            "sharpness": float(sharpness),
            "brightness": float(brightness),
            "contrast": float(contrast),
            "quality_pass": quality_pass,
            "fail_reasons": fail_reasons,
        }

    def _detect_motion_blur(self, gray: np.ndarray) -> bool:
        """Detect motion blur using FFT"""
        try:
            # Compute FFT
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude_spectrum = np.log(np.abs(f_shift) + 1)

            # Motion blur typically shows as streaks in frequency domain
            # Check for high energy in specific directions
            h, w = magnitude_spectrum.shape
            center_h, center_w = h // 2, w // 2

            # Sample horizontal and vertical lines through center
            horizontal_line = magnitude_spectrum[center_h, :]
            vertical_line = magnitude_spectrum[:, center_w]

            # High variance in these lines suggests motion blur
            h_var = np.var(horizontal_line)
            v_var = np.var(vertical_line)

            # Threshold-based detection (tuned empirically)
            threshold = self.motion_blur_variance_threshold
            return h_var > threshold or v_var > threshold
        except Exception as e:
            logger.warning(f"Motion blur detection failed: {e}")
            return False

    def _check_saturation(self, image: np.ndarray) -> bool:
        """Check if image is over-saturated"""
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        saturation = hsv[:, :, 1]

        # Check if too many pixels are highly saturated
        high_sat_pixels = np.sum(saturation > 240)
        total_pixels = saturation.size
        sat_ratio = high_sat_pixels / total_pixels

        # If too many pixels are highly saturated, consider over-saturated
        sat_ratio = high_sat_pixels / total_pixels
        return (sat_ratio < self.saturation_ratio_threshold), sat_ratio
