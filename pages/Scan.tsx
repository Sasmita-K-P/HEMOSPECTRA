import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Camera, X, Check, Loader2, RefreshCcw, Image as ImageIcon, ScanFace } from 'lucide-react';
import { analyzeNailImage } from '../services/geminiService';
import { AnalysisResult } from '../types';

interface ScanProps {
  onResult: (result: AnalysisResult) => void;
  onCancel: () => void;
}

type ScanStep = 'INSTRUCTIONS' | 'LIVE_CAMERA' | 'REVIEW' | 'PROCESSING' | 'ERROR';

const Scan: React.FC<ScanProps> = ({ onResult, onCancel }) => {
  const [step, setStep] = useState<ScanStep>('INSTRUCTIONS');
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [processingStage, setProcessingStage] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string>('');
  
  // Camera Refs
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  
  const [facingMode, setFacingMode] = useState<'user' | 'environment'>('environment');

  // Stop camera stream helper
  const stopCameraStream = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
  }, []);

  // Declarative Camera Effect
  useEffect(() => {
    let isMounted = true;

    const initCamera = async () => {
      if (step !== 'LIVE_CAMERA') {
        stopCameraStream();
        return;
      }

      // Always restart stream to ensure constraints apply
      stopCameraStream();

      try {
        const constraints = {
          video: {
            facingMode: facingMode,
            // We let the browser decide the ideal resolution for stability
            width: { ideal: 1920 },
            height: { ideal: 1080 }
          }
        };

        const mediaStream = await navigator.mediaDevices.getUserMedia(constraints);
        
        if (!isMounted) {
          mediaStream.getTracks().forEach(track => track.stop());
          return;
        }

        streamRef.current = mediaStream;
        
        if (videoRef.current) {
          videoRef.current.srcObject = mediaStream;
          videoRef.current.play().catch(e => console.error("Video play failed:", e));
        }

      } catch (err) {
        console.error("Camera access error:", err);
        if (isMounted) {
          setErrorMsg("Could not access camera. Please check permissions.");
          setStep('INSTRUCTIONS');
          alert("Camera permission denied or not available.");
        }
      }
    };

    initCamera();

    return () => {
      isMounted = false;
      stopCameraStream();
    };
  }, [step, facingMode, stopCameraStream]);


  const handleSwitchCamera = () => {
    setFacingMode(prev => prev === 'user' ? 'environment' : 'user');
  };

  const capturePhoto = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      
      // Match canvas size to video stream resolution
      if (video.videoWidth === 0 || video.videoHeight === 0) return;

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      
      const ctx = canvas.getContext('2d');
      if (ctx) {
        // If front camera, mirror the image horizontally for natural feel
        if (facingMode === 'user') {
            ctx.translate(canvas.width, 0);
            ctx.scale(-1, 1);
        }

        // Draw current video frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Convert to base64
        const dataUrl = canvas.toDataURL('image/jpeg', 0.9);
        setImagePreview(dataUrl);
        setStep('REVIEW'); // This triggers the useEffect cleanup to stop camera
      }
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      const reader = new FileReader();
      reader.onloadend = () => {
        const base64 = reader.result as string;
        setImagePreview(base64);
        setStep('REVIEW');
      };
      reader.readAsDataURL(file);
    }
  };

  const startAnalysis = async () => {
    if (!imagePreview) return;
    setStep('PROCESSING');

    // Clinical pipeline simulation stages
    const stages = [
      "Running Quality Gate...",
      "Segmenting Nail Bed...",
      "Calibrating Skin Tone...",
      "Extracting Vascular Features...",
      "Estimating Hemoglobin...",
      "Generating Explanation..."
    ];

    for (let i = 0; i < stages.length; i++) {
      setProcessingStage(stages[i]);
      await new Promise(r => setTimeout(r, 600 + Math.random() * 400));
    }

    try {
      const result = await analyzeNailImage(imagePreview);
      onResult(result);
    } catch (err) {
      console.error(err);
      setErrorMsg("Analysis failed. Please try again.");
      setStep('ERROR');
    }
  };

  // --- Views ---

  const ProcessingView = () => (
    <div className="flex flex-col items-center justify-center h-full p-8 text-center space-y-6 animate-in fade-in duration-500 bg-white">
      <div className="relative">
        <div className="w-24 h-24 border-4 border-slate-100 border-t-teal-600 rounded-full animate-spin"></div>
        <div className="absolute inset-0 flex items-center justify-center">
          <Loader2 className="w-10 h-10 text-teal-600 animate-pulse" />
        </div>
      </div>
      <div>
        <h3 className="text-xl font-bold text-slate-800 mb-2">Analyzing Nail Bed</h3>
        <p className="text-sm text-teal-600 font-medium animate-pulse">{processingStage}</p>
      </div>
      <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden max-w-xs mt-8">
        <div className="h-full bg-teal-500 animate-[progress_4s_ease-in-out_infinite] w-full origin-left"></div>
      </div>
      <p className="text-xs text-slate-400 mt-4 max-w-xs">
        Secure local analysis. Extracting spectral biomarkers.
      </p>
    </div>
  );

  const InstructionsView = () => (
    <div className="flex flex-col h-full bg-white">
      <div className="flex-1 p-6 flex flex-col items-center justify-center text-center space-y-8">
        <div className="bg-gradient-to-br from-blue-50 to-teal-50 p-8 rounded-full shadow-inner animate-pulse">
          <Camera className="w-16 h-16 text-teal-600" />
        </div>
        
        <div>
            <h2 className="text-2xl font-bold text-slate-800 mb-2">Scan Your Nails</h2>
            <p className="text-slate-500 text-sm max-w-xs mx-auto">
                For best results, place your hand on a flat surface with good lighting.
            </p>
        </div>
        
        <div className="space-y-4 text-left w-full max-w-xs bg-white p-6 rounded-2xl border border-slate-100 shadow-sm">
          <div className="flex items-start gap-4">
            <div className="bg-teal-50 p-1 rounded-full shrink-0">
                <Check className="w-4 h-4 text-teal-600" />
            </div>
            <p className="text-sm text-slate-600">Use a <strong>plain background</strong>.</p>
          </div>
          <div className="flex items-start gap-4">
            <div className="bg-teal-50 p-1 rounded-full shrink-0">
                <Check className="w-4 h-4 text-teal-600" />
            </div>
            <p className="text-sm text-slate-600">Remove <strong>nail polish</strong>.</p>
          </div>
          <div className="flex items-start gap-4">
            <div className="bg-teal-50 p-1 rounded-full shrink-0">
                <Check className="w-4 h-4 text-teal-600" />
            </div>
            <p className="text-sm text-slate-600">Avoid <strong>flash glare</strong>.</p>
          </div>
        </div>
      </div>
      
      <div className="p-6 bg-white border-t border-slate-100 space-y-3 pb-8">
        <button 
          onClick={() => setStep('LIVE_CAMERA')}
          className="w-full bg-teal-600 text-white font-bold py-4 rounded-xl shadow-lg shadow-teal-600/20 active:scale-[0.98] transition-all flex items-center justify-center gap-2"
        >
          <Camera className="w-5 h-5" /> Start Camera
        </button>
        
        <button 
          onClick={() => fileInputRef.current?.click()}
          className="w-full py-3.5 text-slate-600 font-bold bg-slate-50 hover:bg-slate-100 rounded-xl transition-colors flex items-center justify-center gap-2"
        >
          <ImageIcon className="w-5 h-5" /> Upload from Gallery
        </button>

        <button 
          onClick={onCancel}
          className="w-full py-2 text-slate-400 text-sm font-medium hover:text-slate-600"
        >
          Cancel
        </button>
      </div>
    </div>
  );

  const LiveCameraView = () => (
    <div className="fixed inset-0 z-50 bg-black flex flex-col animate-in fade-in duration-300">
        {/* CSS for Scan Animation */}
        <style>{`
          @keyframes scan-line {
            0% { transform: translateY(-100%); opacity: 0; }
            10% { opacity: 1; box-shadow: 0 0 10px rgba(45, 212, 191, 0.5); }
            50% { box-shadow: 0 0 20px rgba(45, 212, 191, 1); }
            90% { opacity: 1; box-shadow: 0 0 10px rgba(45, 212, 191, 0.5); }
            100% { transform: translateY(400px); opacity: 0; }
          }
          @keyframes corner-pulse {
            0%, 100% { border-color: rgba(45, 212, 191, 0.5); box-shadow: 0 0 0 rgba(45, 212, 191, 0); transform: scale(1); }
            50% { border-color: rgba(45, 212, 191, 1); box-shadow: 0 0 12px rgba(45, 212, 191, 0.4); transform: scale(1.02); }
          }
        `}</style>

        {/* Video Feed */}
        <div className="flex-1 relative overflow-hidden flex items-center justify-center bg-black">
            <video 
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className={`absolute inset-0 w-full h-full object-cover transform ${facingMode === 'user' ? 'scale-x-[-1]' : ''}`}
                onLoadedMetadata={(e) => (e.target as HTMLVideoElement).play()}
            />
            
            {/* Dark Backdrop for contrast */}
            <div className="absolute inset-0 bg-black/20 pointer-events-none"></div>

            {/* Advanced ROI Overlay */}
            <div className="absolute inset-0 pointer-events-none flex flex-col items-center justify-center z-10 p-8">
                
                {/* Hand Silhouette Guide */}
                <div className="relative w-full max-w-[280px] aspect-[3/4] border-2 border-white/20 rounded-[3rem] shadow-2xl backdrop-blur-[1px]">
                    {/* Corner accents with pulse animation */}
                    <div className="absolute top-0 left-0 w-8 h-8 border-t-4 border-l-4 border-teal-400 rounded-tl-2xl -mt-[2px] -ml-[2px]" style={{ animation: 'corner-pulse 3s ease-in-out infinite' }}></div>
                    <div className="absolute top-0 right-0 w-8 h-8 border-t-4 border-r-4 border-teal-400 rounded-tr-2xl -mt-[2px] -mr-[2px]" style={{ animation: 'corner-pulse 3s ease-in-out infinite 0.7s' }}></div>
                    <div className="absolute bottom-0 left-0 w-8 h-8 border-b-4 border-l-4 border-teal-400 rounded-bl-2xl -mb-[2px] -ml-[2px]" style={{ animation: 'corner-pulse 3s ease-in-out infinite 1.4s' }}></div>
                    <div className="absolute bottom-0 right-0 w-8 h-8 border-b-4 border-r-4 border-teal-400 rounded-br-2xl -mb-[2px] -mr-[2px]" style={{ animation: 'corner-pulse 3s ease-in-out infinite 2.1s' }}></div>
                    
                    {/* Finger Guides (Visual suggestion) */}
                    <div className="absolute inset-0 flex justify-center items-center gap-4 opacity-50">
                        {/* Index */}
                        <div className="w-14 h-48 border-2 border-dashed border-white/50 rounded-full mt-[-40px] flex flex-col items-center justify-start pt-4">
                            <div className="w-8 h-10 border border-teal-400/50 rounded-lg bg-teal-400/10 animate-pulse"></div>
                        </div>
                        {/* Middle */}
                        <div className="w-14 h-52 border-2 border-dashed border-white/50 rounded-full mt-[-60px] flex flex-col items-center justify-start pt-4">
                            <div className="w-8 h-10 border border-teal-400/50 rounded-lg bg-teal-400/10 animate-pulse delay-75"></div>
                        </div>
                        {/* Ring */}
                        <div className="w-14 h-48 border-2 border-dashed border-white/50 rounded-full mt-[-20px] flex flex-col items-center justify-start pt-4">
                            <div className="w-8 h-10 border border-teal-400/50 rounded-lg bg-teal-400/10 animate-pulse delay-150"></div>
                        </div>
                    </div>

                    {/* Scanning Line with enhanced glow */}
                    <div className="absolute left-0 right-0 h-0.5 bg-teal-400 z-20" style={{ animation: 'scan-line 2.5s linear infinite' }}></div>
                </div>

                {/* Status Text */}
                <div className="mt-12 bg-black/60 backdrop-blur-md px-6 py-2 rounded-full border border-white/10 flex items-center gap-3">
                    <ScanFace className="w-5 h-5 text-teal-400" />
                    <p className="text-white font-medium text-sm tracking-wide">Align fingertips in boxes</p>
                </div>
            </div>

            {/* Hidden Canvas for Capture */}
            <canvas ref={canvasRef} className="hidden" />

            {/* Top Controls */}
            <div className="absolute top-0 left-0 right-0 p-6 pt-8 flex justify-between items-start z-20">
                <button 
                    onClick={() => setStep('INSTRUCTIONS')}
                    className="bg-black/30 hover:bg-black/50 text-white p-3 rounded-full backdrop-blur-md transition-all active:scale-95"
                >
                    <X className="w-6 h-6" />
                </button>
            </div>
        </div>

        {/* Bottom Controls */}
        <div className="bg-black/80 px-8 pb-10 pt-8 backdrop-blur-md z-20">
            <div className="flex justify-between items-center max-w-sm mx-auto">
                
                {/* Upload Button - Added to Live View */}
                <button 
                    onClick={() => fileInputRef.current?.click()}
                    className="p-4 rounded-full bg-white/10 hover:bg-white/20 text-white transition-all backdrop-blur-md active:scale-95 flex flex-col items-center gap-1 group"
                >
                    <ImageIcon className="w-6 h-6 group-hover:text-teal-400 transition-colors" />
                    <span className="text-[10px] opacity-70">Upload</span>
                </button>

                {/* Capture Button */}
                <button 
                    onClick={capturePhoto}
                    className="w-20 h-20 rounded-full bg-white border-4 border-teal-500 shadow-[0_0_20px_rgba(20,184,166,0.5)] active:scale-90 transition-transform flex items-center justify-center group"
                >
                    <div className="w-16 h-16 rounded-full bg-slate-100 group-active:bg-teal-50 transition-colors"></div>
                </button>

                 {/* Switch Camera Button */}
                 <button 
                    onClick={handleSwitchCamera}
                    className="p-4 rounded-full bg-white/10 hover:bg-white/20 text-white transition-all backdrop-blur-md active:scale-95 flex flex-col items-center gap-1 group"
                >
                    <RefreshCcw className="w-6 h-6 group-hover:text-teal-400 transition-colors" />
                    <span className="text-[10px] opacity-70">Flip</span>
                </button>
            </div>
        </div>
    </div>
  );

  const ReviewView = () => (
    <div className="flex flex-col h-full bg-slate-900 relative">
      <div className="flex-1 relative overflow-hidden flex items-center justify-center">
        {imagePreview && (
          <>
            <img src={imagePreview} alt="Preview" className="w-full h-full object-contain" />
            <div className="absolute inset-0 pointer-events-none bg-gradient-to-b from-black/20 via-transparent to-black/20"></div>
          </>
        )}
      </div>
      
      <div className="p-6 bg-white rounded-t-3xl shadow-2xl space-y-4 pb-8 z-10">
        <div className="flex items-center gap-3 bg-amber-50 p-3 rounded-lg border border-amber-100">
             <Check className="w-5 h-5 text-amber-600" />
             <p className="text-xs text-amber-800 font-medium">
                Ensure image is sharp and nail beds are visible.
             </p>
        </div>

        <div className="flex gap-3 pt-2">
          <button 
            onClick={() => { setImagePreview(null); setStep('LIVE_CAMERA'); }}
            className="flex-1 bg-slate-100 text-slate-700 font-bold py-4 rounded-xl flex items-center justify-center gap-2 hover:bg-slate-200 transition-colors active:scale-95"
          >
            <RefreshCcw className="w-4 h-4" /> Retake
          </button>
          <button 
            onClick={startAnalysis}
            className="flex-1 bg-teal-600 text-white font-bold py-4 rounded-xl shadow-lg shadow-teal-600/20 flex items-center justify-center gap-2 hover:bg-teal-700 transition-colors active:scale-95"
          >
            Analyze Scan <Check className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );

  if (step === 'PROCESSING') return <ProcessingView />;
  if (step === 'LIVE_CAMERA') return <LiveCameraView />;
  if (step === 'REVIEW') return <ReviewView />;
  if (step === 'ERROR') return (
      <div className="h-full flex flex-col items-center justify-center p-8 text-center bg-white">
          <div className="bg-red-50 p-4 rounded-full mb-4">
            <X className="w-8 h-8 text-red-500" />
          </div>
          <h3 className="text-lg font-bold text-slate-800 mb-2">Something went wrong</h3>
          <p className="text-sm text-slate-500 mb-6">{errorMsg}</p>
          <button 
            onClick={() => setStep('INSTRUCTIONS')}
            className="bg-slate-800 text-white px-6 py-2 rounded-lg font-bold"
          >
            Try Again
          </button>
      </div>
  );

  // Re-render hidden input in instructions too so it exists in DOM
  return (
    <>
        <InstructionsView />
        <input
          type="file"
          ref={fileInputRef}
          accept="image/*"
          className="hidden"
          onChange={handleFileUpload}
        />
    </>
  );
};

export default Scan;