import React, { useState } from 'react';
import {
  X,
  Upload,
  Smartphone,
  Sparkles,
  MapPin,
  Calendar,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Layers,
  ArrowRight,
  ShieldAlert
} from 'lucide-react';
import { evaluateIntervention } from '../api/client';

/**
 * DrishtiSimulatorModal
 * Simulates the Drishti mobile application field upload for SIH 2026.
 * Provides 1-click test scenario presets for live hackathon judging:
 * 1. Valid Valley Check Dam (GREEN)
 * 2. Ridge Geotag Spoofing Fraud (RED)
 * 3. Monsoon Puddle Fraud (RED)
 * 4. Cloud-Covered Farm Pond (YELLOW - SAR fallback)
 */

const PRESETS = [
  {
    name: '1. Authentic Check Dam',
    subtitle: 'Valley stream thalweg • High NDWI delta',
    tag: 'VALID (GREEN)',
    tagColor: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    asset_type: 'Check Dam',
    latitude: 14.2262,
    longitude: 76.3982,
    date_built: '2023-01-15',
    image_url: 'https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80',
  },
  {
    name: '2. Ridge Spoofing Fraud',
    subtitle: 'Claimed dam on 34° mountain ridge • Zero catchment',
    tag: 'FRAUD (RED)',
    tagColor: 'bg-rose-100 text-rose-800 border-rose-300',
    asset_type: 'Check Dam',
    latitude: 14.2450,
    longitude: 76.3750,
    date_built: '2023-03-22',
    image_url: 'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80',
  },
  {
    name: '3. Monsoon Puddle Fraud',
    subtitle: 'Transient rain puddle claimed as permanent check dam',
    tag: 'FRAUD (RED)',
    tagColor: 'bg-rose-100 text-rose-800 border-rose-300',
    asset_type: 'Check Dam',
    latitude: 14.2218,
    longitude: 76.3918,
    date_built: '2023-07-28',
    image_url: 'https://images.unsplash.com/photo-1516214104703-d870798883c5?auto=format&fit=crop&w=800&q=80',
  },
  {
    name: '4. Cloud-Covered Farm Pond',
    subtitle: '78% cloud cover • Triggers Sentinel-1 SAR radar fallback',
    tag: 'SAR RADAR (YELLOW)',
    tagColor: 'bg-amber-100 text-amber-800 border-amber-300',
    asset_type: 'Farm Pond',
    latitude: 14.2298,
    longitude: 76.3942,
    date_built: '2023-08-14',
    image_url: 'https://images.unsplash.com/photo-1590682680695-43b964a3ae17?auto=format&fit=crop&w=800&q=80',
  },
];

const EVAL_STEPS = [
  'Ingesting field telemetry & geotagged photograph from Drishti...',
  'Vision Agent inspecting civil structure with Gemini 2.5 Flash...',
  'Topo Agent querying PostGIS slope & stream channel proximity...',
  'Satellite Agent computing Sentinel-2 NDWI delta & SAR fallback...',
  'Climate Agent normalizing CHIRPS precipitation against moisture...',
  'Chief Evaluator resolving cross-sensor contradictions & signing verdict...',
];

export default function DrishtiSimulatorModal({ isOpen, onClose, onEvaluationComplete }) {
  if (!isOpen) return null;

  const [assetType, setAssetType] = useState('Check Dam');
  const [latitude, setLatitude] = useState('14.2262');
  const [longitude, setLongitude] = useState('76.3982');
  const [dateBuilt, setDateBuilt] = useState('2023-01-15');
  const [imageUrl, setImageUrl] = useState(
    'https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80'
  );
  const [selectedFile, setSelectedFile] = useState(null);

  const [isEvaluating, setIsEvaluating] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [errorMsg, setErrorMsg] = useState('');

  // Apply quick preset
  const applyPreset = (preset) => {
    setAssetType(preset.asset_type);
    setLatitude(preset.latitude.toString());
    setLongitude(preset.longitude.toString());
    setDateBuilt(preset.date_built);
    setImageUrl(preset.image_url);
    setSelectedFile(null);
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsEvaluating(true);
    setErrorMsg('');
    setCurrentStep(0);

    // Progressive step animation
    const interval = setInterval(() => {
      setCurrentStep((prev) => (prev < EVAL_STEPS.length - 1 ? prev + 1 : prev));
    }, 700);

    try {
      const formData = new FormData();
      formData.append('asset_type', assetType);
      formData.append('latitude', latitude);
      formData.append('longitude', longitude);
      formData.append('date_built', dateBuilt);

      if (selectedFile) {
        formData.append('image', selectedFile);
      } else {
        formData.append('image_url', imageUrl);
      }

      const result = await evaluateIntervention(formData);
      clearInterval(interval);
      setCurrentStep(EVAL_STEPS.length - 1);

      // Brief delay to display completed stepper
      setTimeout(() => {
        setIsEvaluating(false);
        onEvaluationComplete(result);
        onClose();
      }, 600);
    } catch (err) {
      clearInterval(interval);
      setIsEvaluating(false);
      setErrorMsg(err.message || 'Evaluation failed. Please verify backend is running on localhost:8000.');
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 animate-in fade-in duration-200">
      <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full overflow-hidden border border-slate-200 flex flex-col font-sans max-h-[92vh]">
        {/* MODAL HEADER */}
        <div className="px-6 py-4 border-b border-slate-100 bg-slate-50/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-emerald-600 text-white shadow-xs">
              <Smartphone className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-slate-900 text-base flex items-center gap-2">
                Simulate Drishti Field Upload
                <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300">
                  Mobile Ingestion
                </span>
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Trigger autonomous multi-agent verification (SIH 2026 Problem SIH26015)
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            disabled={isEvaluating}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-200/60 transition disabled:opacity-50"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* MODAL BODY */}
        <div className="p-6 overflow-y-auto space-y-5">
          {/* 1. HACKATHON LIVE DEMO PRESETS */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-amber-500" />
                Live Demo Presets (Instant Hackathon Scenarios)
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2.5">
              {PRESETS.map((p, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => applyPreset(p)}
                  disabled={isEvaluating}
                  className="p-3 text-left rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-emerald-50/60 hover:border-emerald-300 transition group disabled:opacity-50"
                >
                  <div className="flex items-center justify-between gap-1 mb-1">
                    <span className="font-bold text-xs text-slate-800 group-hover:text-emerald-900">
                      {p.name}
                    </span>
                    <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded border ${p.tagColor}`}>
                      {p.tag}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 line-clamp-1">{p.subtitle}</p>
                </button>
              ))}
            </div>
          </div>

          {/* 2. INPUT FORM */}
          <form onSubmit={handleSubmit} className="space-y-4 pt-2 border-t border-slate-100">
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Claimed Asset Type</label>
                <select
                  value={assetType}
                  onChange={(e) => setAssetType(e.target.value)}
                  disabled={isEvaluating}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 bg-white font-medium text-slate-800 focus:ring-2 focus:ring-emerald-500 focus:outline-hidden disabled:bg-slate-100"
                >
                  <option value="Check Dam">Check Dam (Masonry / Concrete)</option>
                  <option value="Farm Pond">Farm Pond (Excavated / Bunded)</option>
                  <option value="Percolation Tank">Percolation Tank</option>
                  <option value="Gully Plug">Gully Plug (Loose Boulder)</option>
                  <option value="Contour Trench">Contour Trench</option>
                  <option value="Afforestation">Afforestation / Plantation</option>
                </select>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1 flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5 text-slate-400" /> Date Built / Surveyed
                </label>
                <input
                  type="date"
                  value={dateBuilt}
                  onChange={(e) => setDateBuilt(e.target.value)}
                  disabled={isEvaluating}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 font-mono text-slate-800 focus:ring-2 focus:ring-emerald-500 focus:outline-hidden disabled:bg-slate-100"
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1 flex items-center gap-1">
                  <MapPin className="w-3.5 h-3.5 text-slate-400" /> Latitude (Decimal Degrees)
                </label>
                <input
                  type="number"
                  step="0.0001"
                  value={latitude}
                  onChange={(e) => setLatitude(e.target.value)}
                  disabled={isEvaluating}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 font-mono text-slate-800 focus:ring-2 focus:ring-emerald-500 focus:outline-hidden disabled:bg-slate-100"
                  required
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1 flex items-center gap-1">
                  <MapPin className="w-3.5 h-3.5 text-slate-400" /> Longitude (Decimal Degrees)
                </label>
                <input
                  type="number"
                  step="0.0001"
                  value={longitude}
                  onChange={(e) => setLongitude(e.target.value)}
                  disabled={isEvaluating}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 font-mono text-slate-800 focus:ring-2 focus:ring-emerald-500 focus:outline-hidden disabled:bg-slate-100"
                  required
                />
              </div>
            </div>

            {/* Field Photo Input */}
            <div className="text-xs space-y-1.5">
              <label className="block font-bold text-slate-700 flex items-center gap-1">
                <Upload className="w-3.5 h-3.5 text-slate-400" /> Geotagged Field Photo
              </label>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleFileChange}
                    disabled={isEvaluating}
                    className="w-full text-[11px] text-slate-500 file:mr-2 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-bold file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200"
                  />
                  {selectedFile && (
                    <span className="text-[10px] text-emerald-600 block mt-1">
                      Selected: {selectedFile.name}
                    </span>
                  )}
                </div>
                <div>
                  <input
                    type="url"
                    placeholder="Or enter Image URL"
                    value={imageUrl}
                    onChange={(e) => setImageUrl(e.target.value)}
                    disabled={isEvaluating || Boolean(selectedFile)}
                    className="w-full px-3 py-1.5 rounded-lg border border-slate-300 font-sans text-xs focus:ring-2 focus:ring-emerald-500 focus:outline-hidden disabled:bg-slate-100"
                  />
                </div>
              </div>
            </div>

            {/* Error Message */}
            {errorMsg && (
              <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
                <span>{errorMsg}</span>
              </div>
            )}

            {/* EVALUATION PROGRESS STEPPER */}
            {isEvaluating && (
              <div className="p-4 rounded-xl bg-slate-900 text-white space-y-3 animate-in fade-in">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold flex items-center gap-2 text-emerald-400">
                    <Cpu className="w-4 h-4 animate-spin" />
                    Multi-Agent LangGraph Deliberation in Progress...
                  </span>
                  <span className="font-mono text-slate-400">
                    Step {currentStep + 1} of {EVAL_STEPS.length}
                  </span>
                </div>

                <div className="space-y-1.5">
                  {EVAL_STEPS.map((step, idx) => (
                    <div
                      key={idx}
                      className={`flex items-center gap-2 text-[11px] transition-opacity duration-200 ${
                        idx === currentStep
                          ? 'text-emerald-300 font-bold opacity-100'
                          : idx < currentStep
                          ? 'text-slate-400 opacity-60'
                          : 'text-slate-600 opacity-30'
                      }`}
                    >
                      {idx < currentStep ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                      ) : idx === currentStep ? (
                        <div className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
                      ) : (
                        <div className="w-2 h-2 rounded-full bg-slate-700" />
                      )}
                      <span>{step}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* ACTION BUTTON */}
            <div className="pt-2 flex items-center justify-end gap-3">
              <button
                type="button"
                onClick={onClose}
                disabled={isEvaluating}
                className="px-4 py-2 rounded-lg text-slate-600 font-medium text-xs hover:bg-slate-100 transition disabled:opacity-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isEvaluating}
                className="px-5 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-md shadow-emerald-600/20 flex items-center gap-2 transition disabled:opacity-50"
              >
                {isEvaluating ? (
                  <>
                    <Cpu className="w-4 h-4 animate-spin" /> Agents Deliberating...
                  </>
                ) : (
                  <>
                    Trigger Multi-Agent Evaluation <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
