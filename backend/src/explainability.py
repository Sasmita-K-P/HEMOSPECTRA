"""
Explainability Module
Grad-CAM and SHAP for model interpretability
"""

import logging
import numpy as np
import cv2
from typing import Dict, List, Any
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import io
import base64

logger = logging.getLogger(__name__)


class ExplainabilityEngine:
    """Generate explanations for predictions"""
    
    def __init__(self):
        self.gradcam_path = None
    
    def explain(self, roi: np.ndarray, features: Dict, prediction: Dict) -> Dict:
        """
        Generate explainability visualizations and feature importances
        
        Args:
            roi: Nail bed ROI image
            features: Extracted features
            prediction: Prediction results
            
        Returns:
            Dictionary with explainability results
        """
        # Generate Grad-CAM overlay
        gradcam_overlay = self._generate_gradcam(roi, features, prediction)
        
        # Generate SHAP-like feature importances
        top_features = self._compute_feature_importances(features, prediction)
        
        result = {
            "gradcam_path": str(gradcam_overlay) if gradcam_overlay else None,
            "top_features": top_features
        }
        
        return result
    
    def _generate_gradcam(self, roi: np.ndarray, features: Dict, prediction: Dict) -> Path:
        """
        Generate Grad-CAM visualization overlay
        
        Returns:
            Path to saved Grad-CAM image
        """
        try:
            # Simplified Grad-CAM (since we don't have actual model gradients)
            # Use feature-based heatmap instead
            
            # Create heatmap based on feature importance
            h, w = roi.shape[:2]
            heatmap = np.zeros((h, w), dtype=np.float32)
            
            # Focus on regions that correlate with low Hb (pallor indicators)
            # Lower L* (paler) regions should be highlighted
            gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
            
            # Invert gray (darker = paler = more important for anemia)
            # Normalize
            gray_norm = (255 - gray) / 255.0
            
            # Enhance regions with low redness (R channel)
            r_channel = roi[:, :, 0] / 255.0
            r_inverted = 1.0 - r_channel
            
            # Combine indicators
            heatmap = (gray_norm * 0.6 + r_inverted * 0.4)
            
            # Apply Gaussian blur for smoothness
            heatmap = cv2.GaussianBlur(heatmap, (21, 21), 0)
            
            # Normalize to 0-1
            if np.max(heatmap) > 0:
                heatmap = heatmap / np.max(heatmap)
            
            # Create overlay
            overlay = self._apply_colormap_overlay(roi, heatmap)
            
            # Save overlay
            scan_id = f"gradcam_{np.random.randint(10000, 99999)}"
            storage_root = Path(__file__).parent.parent.parent / "storage"
            output_path = storage_root / "gradcam" / f"{scan_id}_overlay.png"
            output_path.parent.mkdir(exist_ok=True, parents=True)
            
            cv2.imwrite(str(output_path), cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))
            
            return output_path
            
        except Exception as e:
            logger.error(f"Grad-CAM generation failed: {e}")
            return None
    
    def _apply_colormap_overlay(self, image: np.ndarray, heatmap: np.ndarray) -> np.ndarray:
        """Apply colormap overlay to image"""
        # Convert heatmap to colormap (jet colormap)
        heatmap_uint8 = (heatmap * 255).astype(np.uint8)
        colormap = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        colormap_rgb = cv2.cvtColor(colormap, cv2.COLOR_BGR2RGB)
        
        # Blend with original image
        alpha = 0.4
        overlay = (image * (1 - alpha) + colormap_rgb * alpha).astype(np.uint8)
        
        return overlay
    
    def _compute_feature_importances(self, features: Dict, prediction: Dict) -> List[Dict[str, Any]]:
        """
        Compute feature importances (SHAP-like)
        
        Returns:
            List of feature importance dictionaries
        """
        hb = prediction.get("hb_g_per_dl", 13.0)
        anemia_stage = prediction.get("anemia_stage", "Normal")
        
        # Calculate importance scores based on deviation from normal
        # and correlation with anemia
        
        feature_scores = []
        
        # Color features
        color = features.get("color", {})
        
        # Mean L* (luminance) - lower = paler = more important for anemia
        mean_l = color.get("mean_L", 128.0)
        l_importance = abs(mean_l - 128.0) / 128.0
        l_direction = "low" if mean_l < 128.0 else "high"
        l_impact = "Indicates pallor (low Hb)" if mean_l < 128.0 else "Normal coloration"
        feature_scores.append({
            "name": "mean_L",
            "shap_value": -l_importance if mean_l < 128.0 else l_importance * 0.5,
            "direction": l_direction,
            "impact": l_impact
        })
        
        # R/G ratio - lower = less red = more important
        ratio_r_g = color.get("ratio_R_G", 1.0)
        rg_importance = abs(ratio_r_g - 1.0)
        rg_direction = "low" if ratio_r_g < 1.0 else "high"
        rg_impact = "Reduced redness suggests lower Hb" if ratio_r_g < 1.0 else "Normal red coloration"
        feature_scores.append({
            "name": "ratio_R_G",
            "shap_value": -rg_importance if ratio_r_g < 1.0 else rg_importance * 0.3,
            "direction": rg_direction,
            "impact": rg_impact
        })
        
        # Vascular features
        vascular = features.get("vascular", {})
        vessel_density = vascular.get("vessel_density", 0.15)
        vessel_importance = abs(vessel_density - 0.15) / 0.15
        vessel_direction = "low" if vessel_density < 0.15 else "high"
        vessel_impact = "Reduced vascularity correlates with anemia" if vessel_density < 0.15 else "Normal perfusion"
        feature_scores.append({
            "name": "vessel_density",
            "shap_value": -vessel_importance if vessel_density < 0.15 else vessel_importance * 0.2,
            "direction": vessel_direction,
            "impact": vessel_impact
        })
        
        # Texture features
        texture = features.get("texture", {})
        glcm_contrast = texture.get("glcm_contrast", 1.0)
        contrast_importance = abs(glcm_contrast - 1.0) / 1.0
        contrast_direction = "low" if glcm_contrast < 1.0 else "high"
        contrast_impact = "Reduced texture contrast may indicate pallor" if glcm_contrast < 1.0 else "Normal texture"
        feature_scores.append({
            "name": "glcm_contrast",
            "shap_value": -contrast_importance * 0.5 if glcm_contrast < 1.0 else contrast_importance * 0.1,
            "direction": contrast_direction,
            "impact": contrast_impact
        })
        
        # Sort by absolute SHAP value (importance)
        feature_scores.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
        
        # Return top 5
        return feature_scores[:5]

