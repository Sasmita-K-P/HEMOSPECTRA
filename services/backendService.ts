import { AnalysisResult, AnemiaClass } from "../types";

// Backend API configuration
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";

// Safe UUID helper
const safeUUID = () => {
  try {
    if (typeof crypto !== 'undefined' && typeof (crypto as any).randomUUID === 'function') {
      return (crypto as any).randomUUID();
    }
  } catch (_) {
    // ignore
  }
  return `mock-${Date.now()}-${Math.floor(Math.random() * 1e9)}`;
};

// Convert backend response to frontend AnalysisResult format
const convertBackendResponse = (backendResponse: any, imageUrl: string): AnalysisResult => {
  // Map anemia stage string to enum
  const anemiaStageMap: Record<string, AnemiaClass> = {
    'Normal': AnemiaClass.NORMAL,
    'Mild': AnemiaClass.MILD,
    'Moderate': AnemiaClass.MODERATE,
    'Severe': AnemiaClass.SEVERE
  };

  const anemiaStage = backendResponse.prediction?.anemia_stage
    ? anemiaStageMap[backendResponse.prediction.anemia_stage] || AnemiaClass.NORMAL
    : AnemiaClass.NORMAL;

  // Convert top features to ExplanationFeature format
  const topFeatures = (backendResponse.explainability?.top_features || []).map((feat: any) => ({
    name: feat.name,
    direction: feat.direction || 'normal',
    impact: feat.impact || ''
  }));

  // Sanitize hemoglobin values - CRITICAL safety check
  let hbValue = backendResponse.prediction?.hb_g_per_dl || 0;
  let hbCi = backendResponse.prediction?.hb_ci_95 || [0, 0];

  // Validate and clamp Hb to clinical range (7-17 g/dL)
  if (typeof hbValue !== 'number' || !isFinite(hbValue) || hbValue < 6 || hbValue > 18) {
    console.warn('Invalid Hb value from backend:', hbValue, 'using default 11.5');
    hbValue = 11.5;
    hbCi = [10.3, 12.7];
  } else {
    // Clamp to clinical range and round to 1 decimal
    hbValue = Math.max(7.0, Math.min(17.0, hbValue));
    hbValue = Math.round(hbValue * 10) / 10;
  }

  // Validate CI values
  if (!Array.isArray(hbCi) || hbCi.length !== 2) {
    hbCi = [hbValue - 1.2, hbValue + 1.2];
  } else {
    hbCi = [
      isFinite(hbCi[0]) ? Math.max(6.0, Math.min(hbValue, Math.round(hbCi[0] * 10) / 10)) : hbValue - 1.2,
      isFinite(hbCi[1]) ? Math.min(18.0, Math.max(hbValue, Math.round(hbCi[1] * 10) / 10)) : hbValue + 1.2
    ];
  }

  return {
    id: backendResponse.scan_id || safeUUID(),
    timestamp: Date.now(),
    hb_estimate_g_dl: hbValue,
    hb_ci_95: hbCi,
    anemia_class: anemiaStage,
    confidence: 1.0 - (backendResponse.prediction?.uncertainty || 0.5), // Convert uncertainty to confidence
    tone_group: backendResponse.preprocessing?.tone_cluster || 3,
    quality_flags: {
      sharpness_ok: backendResponse.quality?.quality_pass || false,
      brightness_ok: backendResponse.quality?.quality_pass || false,
      glare_detected: (backendResponse.preprocessing?.glare_mask_coverage || 0) > 0.05
    },
    explanations: {
      top_contributing_features: topFeatures
    },
    imageUrl: imageUrl
  };
};

export const analyzeNailImage = async (base64Image: string): Promise<AnalysisResult> => {
  try {
    // Remove data URL prefix if present
    const cleanBase64 = base64Image.includes(',')
      ? base64Image.split(',')[1]
      : base64Image;

    // Create FormData for multipart upload
    const formData = new FormData();

    // Convert base64 to blob
    const byteCharacters = atob(cleanBase64);
    const byteNumbers = new Array(byteCharacters.length);
    for (let i = 0; i < byteCharacters.length; i++) {
      byteNumbers[i] = byteCharacters.charCodeAt(i);
    }
    const byteArray = new Uint8Array(byteNumbers);
    const blob = new Blob([byteArray], { type: 'image/jpeg' });

    formData.append('file', blob, 'nail_image.jpg');

    // Optional metadata
    const metadata = {
      timestamp: new Date().toISOString(),
      device_model: navigator.userAgent,
    };
    formData.append('device_model', metadata.device_model);
    formData.append('timestamp', metadata.timestamp);

    // Call backend API
    const response = await fetch(`${BACKEND_URL}/api/v1/scan`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      
      // Handle hand detection error specifically
      if (errorData.error === 'NO_HAND_DETECTED') {
        throw new Error(errorData.message || 'No hand detected in the image. Please ensure the image shows a clear view of your fingernail with visible skin and finger.');
      }
      
      throw new Error(errorData.message || errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
    }

    const backendResponse = await response.json();

    // If backend reports quality failure, do not throw — return result with low-quality flags
    const qcPassed = !!backendResponse.quality?.quality_pass;
    if (!qcPassed) {
      console.warn('Backend QC reported failure:', backendResponse.quality?.fail_reasons || []);
      // Still convert and return response; frontend UI can display a warning based on the quality flags
      const result = convertBackendResponse(backendResponse, base64Image);
      // Attach lowQuality flag and raw QC info for UI
      (result as any).lowQuality = true;
      (result as any).qc = backendResponse.quality;
      return result;
    }

    // Check for uncertainty flag
    if (backendResponse.prediction?.uncertainty_flag === 'RETAKE_OR_LAB_CONFIRM') {
      // Still return result but with low confidence
      return convertBackendResponse(backendResponse, base64Image);
    }

    return convertBackendResponse(backendResponse, base64Image);

  } catch (error: any) {
    console.error("Backend analysis failed:", error);

    // If backend is not available, provide helpful error
    if (error.message?.includes('Failed to fetch') || error.message?.includes('NetworkError')) {
      throw new Error('Backend server is not available. Please ensure the backend is running on ' + BACKEND_URL);
    }

    throw error;
  }
};

// Health check function
export const checkBackendHealth = async (): Promise<boolean> => {
  try {
    const response = await fetch(`${BACKEND_URL}/api/v1/health`);
    return response.ok;
  } catch {
    return false;
  }
};

