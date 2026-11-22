import React, { useState } from 'react';
import {
  X,
  ShieldCheck,
  AlertTriangle,
  XCircle,
  CheckCircle2,
  MapPin,
  Calendar,
  Layers,
  IndianRupee,
  Activity,
  Maximize2,
  ExternalLink,
  Info
} from 'lucide-react';
import AgentDebateLog from './AgentDebateLog';
import EcologicalChart from './EcologicalChart';

/**
 * InspectionDrawer
 * Right slide-over panel displaying:
 * - Claimed Asset vs Observed Asset
 * - Field photograph with zoom/inspection
 * - Score badge (0-100) and Recommended Action pill
 * - Multi-Agent Debate Log chat-UI
 * - Recharts Ecological Proof timeline chart
 */
export default function InspectionDrawer({ asset, onClose }) {
  if (!asset) return null;

  const [activeTab, setActiveTab] = useState('audit'); // 'audit' | 'chart' | 'photo'
  const [photoZoom, setPhotoZoom] = useState(false);

  const statusColor = (asset.status_color || 'YELLOW').toUpperCase();
  const score = asset.final_confidence_score !== undefined ? asset.final_confidence_score : 50;

  // Status Styling Configuration
  const statusStyles = {
    GREEN: {
      badgeBg: 'bg-emerald-50 text-emerald-800 border-emerald-300',
      pillBg: 'bg-emerald-600 text-white',
      scoreRing: 'text-emerald-500',
      label: 'Auto-Verified',
      icon: CheckCircle2,
    },
    YELLOW: {
      badgeBg: 'bg-amber-50 text-amber-800 border-amber-300',
      pillBg: 'bg-amber-600 text-white',
      scoreRing: 'text-amber-500',
      label: 'Desk Review Required',
      icon: AlertTriangle,
    },
    RED: {
      badgeBg: 'bg-rose-50 text-rose-800 border-rose-300',
      pillBg: 'bg-rose-600 text-white',
      scoreRing: 'text-rose-500',
      label: 'Fraud / Field Audit Flagged',
      icon: XCircle,
    },
  }[statusColor] || {
    badgeBg: 'bg-slate-100 text-slate-800 border-slate-300',
    pillBg: 'bg-slate-600 text-white',
    scoreRing: 'text-slate-500',
    label: 'Under Evaluation',
    icon: Info,
  };

  const StatusIcon = statusStyles.icon;

  return (
    <div className="fixed inset-y-0 right-0 z-40 w-full max-w-xl bg-white shadow-2xl border-l border-slate-200 flex flex-col font-sans animate-in slide-in-from-right duration-200">
      {/* 1. DRAWER HEADER */}
      <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/70">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-emerald-600 text-white shadow-xs">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-bold text-slate-900 text-base font-mono">
                {asset.id || asset.intervention_id}
              </h3>
              <span
                className={`text-[11px] font-bold px-2 py-0.5 rounded-full border ${statusStyles.badgeBg} flex items-center gap-1`}
              >
                <StatusIcon className="w-3 h-3" />
                {statusStyles.label}
              </span>
            </div>
            <p className="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
              <MapPin className="w-3 h-3 text-slate-400" />
              {Number(asset.latitude).toFixed(4)}° N, {Number(asset.longitude).toFixed(4)}° E
            </p>
          </div>
        </div>

        <button
          onClick={onClose}
          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-200/60 transition"
          title="Close drawer (Esc)"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* 2. QUICK METRIC & VERDICT BANNER */}
      <div className="px-5 py-3.5 bg-gradient-to-r from-slate-900 to-slate-800 text-white flex items-center justify-between">
        <div className="flex items-center gap-4">
          {/* Circular Score Gauge */}
          <div className="relative w-14 h-14 flex items-center justify-center">
            <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
              <path
                className="text-slate-700"
                strokeWidth="3.5"
                stroke="currentColor"
                fill="none"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
              <path
                className={statusStyles.scoreRing}
                strokeDasharray={`${score}, 100`}
                strokeWidth="3.5"
                strokeLinecap="round"
                stroke="currentColor"
                fill="none"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
            </svg>
            <div className="absolute flex flex-col items-center justify-center">
              <span className="text-sm font-extrabold font-mono leading-none">{score}</span>
              <span className="text-[8px] text-slate-400 uppercase">Score</span>
            </div>
          </div>

          <div>
            <span className="text-[10px] font-bold tracking-wider uppercase text-slate-400">
              Recommended Action
            </span>
            <div className="flex items-center gap-2 mt-0.5">
              <span
                className={`text-xs font-bold px-2.5 py-1 rounded-md shadow-xs ${statusStyles.pillBg}`}
              >
                {asset.recommended_action || 'Pending Review'}
              </span>
            </div>
          </div>
        </div>

        <div className="text-right text-xs space-y-0.5">
          <div className="text-slate-400 flex items-center justify-end gap-1">
            <Calendar className="w-3 h-3" /> Built: <span className="text-slate-200 font-mono">{asset.date_built || '2023-01-15'}</span>
          </div>
          <div className="text-slate-400 flex items-center justify-end gap-1">
            <IndianRupee className="w-3 h-3" /> Claimed: <span className="text-emerald-400 font-bold">₹{asset.claimed_cost_lakhs || '4.5'} Lakhs</span>
          </div>
        </div>
      </div>

      {/* 3. TABS NAVIGATION */}
      <div className="flex border-b border-slate-200 px-5 bg-white text-xs font-medium text-slate-600">
        <button
          onClick={() => setActiveTab('audit')}
          className={`py-3 px-3 border-b-2 font-bold transition flex items-center gap-1.5 ${
            activeTab === 'audit'
              ? 'border-emerald-600 text-emerald-800'
              : 'border-transparent hover:text-slate-900'
          }`}
        >
          <ShieldCheck className="w-4 h-4" /> Agent Audit Thread
        </button>
        <button
          onClick={() => setActiveTab('chart')}
          className={`py-3 px-3 border-b-2 font-bold transition flex items-center gap-1.5 ${
            activeTab === 'chart'
              ? 'border-emerald-600 text-emerald-800'
              : 'border-transparent hover:text-slate-900'
          }`}
        >
          <Activity className="w-4 h-4" /> Ecological Proof
        </button>
        <button
          onClick={() => setActiveTab('photo')}
          className={`py-3 px-3 border-b-2 font-bold transition flex items-center gap-1.5 ${
            activeTab === 'photo'
              ? 'border-emerald-600 text-emerald-800'
              : 'border-transparent hover:text-slate-900'
          }`}
        >
          <Layers className="w-4 h-4" /> Drishti Photo & GIS
        </button>
      </div>

      {/* 4. SCROLLABLE TAB CONTENT */}
      <div className="flex-1 overflow-y-auto p-5 space-y-5">
        {/* TAB 1: MULTI-AGENT AUDIT THREAD */}
        {activeTab === 'audit' && (
          <div className="space-y-4">
            {/* Asset Claim vs Observation Card */}
            <div className="grid grid-cols-2 gap-3 p-3.5 bg-slate-50 rounded-xl border border-slate-200 text-xs">
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400">Claimed Asset</span>
                <p className="font-bold text-slate-800 text-sm mt-0.5">{asset.asset_type || asset.type}</p>
                <span className="text-[10px] text-slate-500">Drishti Ingestion Record</span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400">Observed By Vision</span>
                <p className="font-bold text-slate-900 text-sm mt-0.5">
                  {asset.vision_result?.asset_type_observed || asset.asset_type || 'Check Dam'}
                </p>
                <span className="text-[10px] text-emerald-700 font-semibold">Gemini 2.5 Flash VLM</span>
              </div>
            </div>

            {/* Agent Debate Feed */}
            <AgentDebateLog debateLog={asset.agent_debate_log} />

            {/* Quick Chart Preview in Audit Tab */}
            <EcologicalChart
              data={asset.ecological_time_series}
              dateBuilt={asset.date_built}
              statusColor={statusColor}
            />
          </div>
        )}

        {/* TAB 2: ECOLOGICAL PROOF TIMELINE */}
        {activeTab === 'chart' && (
          <div className="space-y-4">
            <EcologicalChart
              data={asset.ecological_time_series}
              dateBuilt={asset.date_built}
              statusColor={statusColor}
            />

            {/* Technical Indices Details */}
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-[10px] font-bold text-slate-500 uppercase">Sentinel-2 NDWI Delta</span>
                <p className="text-base font-bold font-mono text-sky-700 mt-0.5">
                  {asset.satellite_result?.ndwi_delta !== undefined
                    ? `${asset.satellite_result.ndwi_delta > 0 ? '+' : ''}${asset.satellite_result.ndwi_delta}`
                    : '+0.38'}
                </p>
                <p className="text-[10px] text-slate-500 mt-1">
                  Normalized Difference Water Index McFeeters formula: (B3 - B8) / (B3 + B8) in 100m buffer.
                </p>
              </div>

              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-[10px] font-bold text-slate-500 uppercase">CHIRPS Rainfall 7-Day</span>
                <p className="text-base font-bold font-mono text-indigo-700 mt-0.5">
                  {asset.climate_result?.rainfall_7d_mm !== undefined
                    ? `${asset.climate_result.rainfall_7d_mm} mm`
                    : '18.5 mm'}
                </p>
                <p className="text-[10px] text-slate-500 mt-1">
                  Daily precipitation used to normalize seasonal puddles from permanent storage.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* TAB 3: DRISHTI FIELD PHOTO & GIS TELEMETRY */}
        {activeTab === 'photo' && (
          <div className="space-y-4">
            {/* Field Photo Display */}
            <div className="relative rounded-xl overflow-hidden border border-slate-200 bg-slate-900 shadow-sm">
              <img
                src={asset.image_url || 'https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80'}
                alt="Field Inspection"
                className="w-full h-64 object-cover hover:scale-105 transition duration-300"
              />
              <div className="absolute bottom-0 inset-x-0 bg-gradient-to-t from-slate-950/80 to-transparent p-3 text-white flex items-center justify-between text-xs">
                <span>Drishti Geotagged Capture</span>
                <button
                  onClick={() => setPhotoZoom(true)}
                  className="px-2 py-1 rounded bg-white/20 hover:bg-white/30 backdrop-blur-xs flex items-center gap-1 text-[11px]"
                >
                  <Maximize2 className="w-3 h-3" /> Full View
                </button>
              </div>
            </div>

            {/* GIS & Topo Telemetry */}
            <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 space-y-2.5 text-xs">
              <h5 className="font-bold text-slate-900 uppercase text-[11px] tracking-wider">
                Geospatial & Topographic Telemetry
              </h5>
              <div className="grid grid-cols-2 gap-y-2 text-slate-600">
                <div>
                  <span className="text-slate-400 block text-[10px]">GROUND SLOPE</span>
                  <strong className="text-slate-900 font-mono text-sm">{asset.slope_degrees || 2.4}°</strong>
                  <span className="text-[10px] block text-slate-400">WDC-PMKSY Threshold: ≤ 15°</span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">STREAM OFFSET</span>
                  <strong className="text-slate-900 font-mono text-sm">{asset.dist_to_drainage_m || 12.0} m</strong>
                  <span className="text-[10px] block text-slate-400">Natural Drainage Thalweg</span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">TERRAIN ZONE</span>
                  <strong className="text-slate-900">{asset.terrain_type || 'Valley Alluvial Reach'}</strong>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">SAR RADAR FALLBACK</span>
                  <strong className="text-slate-900 font-mono">
                    {asset.satellite_result?.sar_fallback_used ? 'ACTIVATED (-15 dB)' : 'NOT REQUIRED'}
                  </strong>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* FULL PHOTO ZOOM MODAL */}
      {photoZoom && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 backdrop-blur-xs"
          onClick={() => setPhotoZoom(false)}
        >
          <div className="relative max-w-3xl w-full bg-slate-900 rounded-2xl overflow-hidden shadow-2xl p-2">
            <img
              src={asset.image_url}
              alt="Zoomed field photo"
              className="w-full h-auto max-h-[80vh] object-contain rounded-xl"
            />
            <button
              onClick={() => setPhotoZoom(false)}
              className="absolute top-4 right-4 p-2 rounded-full bg-black/60 text-white hover:bg-black"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
