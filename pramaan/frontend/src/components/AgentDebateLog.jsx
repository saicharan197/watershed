import React from 'react';
import {
  Eye,
  Mountain,
  Satellite,
  CloudRain,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  HelpCircle
} from 'lucide-react';

/**
 * AgentDebateLog
 * Renders the multi-agent deliberation between:
 * 1. Vision Agent (Gemini 2.5 Flash on field photo)
 * 2. Topo Agent (PostGIS DEM slope & drainage query)
 * 3. Satellite Agent (Sentinel-2 NDWI/NDVI & Sentinel-1 SAR radar fallback)
 * 4. Climate Agent (CHIRPS precipitation normalization)
 * 5. Chief Evaluator (Gemini 2.5 synthesizer resolving contradictions)
 */

const AGENT_CONFIGS = {
  'Vision Agent': {
    icon: Eye,
    color: 'border-blue-200 bg-blue-50/60 text-blue-900',
    badgeColor: 'bg-blue-100 text-blue-800 border-blue-200',
    title: 'Zero-Shot Vision Agent',
    sub: 'Gemini 2.5 Flash • Civil Engineering VLM',
  },
  'Topo Agent': {
    icon: Mountain,
    color: 'border-amber-200 bg-amber-50/60 text-amber-900',
    badgeColor: 'bg-amber-100 text-amber-800 border-amber-200',
    title: 'Topography & Drainage Agent',
    sub: 'PostGIS DEM • Slope & Stream Thalweg',
  },
  'Satellite Agent': {
    icon: Satellite,
    color: 'border-sky-200 bg-sky-50/60 text-sky-900',
    badgeColor: 'bg-sky-100 text-sky-800 border-sky-200',
    title: 'Earth Observation Agent',
    sub: 'Sentinel-2 NDWI/NDVI • Sentinel-1 SAR Radar',
  },
  'Climate Agent': {
    icon: CloudRain,
    color: 'border-indigo-200 bg-indigo-50/60 text-indigo-900',
    badgeColor: 'bg-indigo-100 text-indigo-800 border-indigo-200',
    title: 'Climate Normalization Agent',
    sub: 'CHIRPS Daily Precipitation Engine',
  },
  'Chief Evaluator': {
    icon: ShieldCheck,
    color: 'border-emerald-300 bg-emerald-50/80 text-emerald-950 ring-1 ring-emerald-500/20',
    badgeColor: 'bg-emerald-600 text-white border-emerald-600 font-bold',
    title: 'Chief Integrity Evaluator',
    sub: 'Contradiction Detector & Synthesis Verdict',
  },
};

function getVerdictBadge(verdict) {
  const v = (verdict || '').toUpperCase();
  if (v === 'PASS' || v === 'APPROVED') {
    return (
      <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300">
        <CheckCircle2 className="w-3 h-3 text-emerald-600" /> {v}
      </span>
    );
  }
  if (v === 'WARN' || v === 'REVIEW') {
    return (
      <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-300">
        <AlertTriangle className="w-3 h-3 text-amber-600" /> {v}
      </span>
    );
  }
  if (v === 'FAIL' || v === 'REJECTED') {
    return (
      <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 border border-rose-300">
        <XCircle className="w-3 h-3 text-rose-600" /> {v}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
      <HelpCircle className="w-3 h-3" /> {verdict}
    </span>
  );
}

export default function AgentDebateLog({ debateLog }) {
  if (!debateLog || debateLog.length === 0) {
    return (
      <div className="p-4 text-center text-slate-400 bg-slate-50 rounded-xl border border-dashed border-slate-200">
        <p className="text-xs">No multi-agent debate logs recorded for this claim.</p>
      </div>
    );
  }

  return (
    <div className="space-y-3 font-sans">
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
          Autonomous Agent Deliberation Thread
        </h4>
        <span className="text-[11px] text-slate-400 font-mono">
          {debateLog.length} Specialized Nodes
        </span>
      </div>

      <div className="space-y-2.5">
        {debateLog.map((entry, idx) => {
          const config = AGENT_CONFIGS[entry.agent] || {
            icon: HelpCircle,
            color: 'border-slate-200 bg-slate-50 text-slate-900',
            badgeColor: 'bg-slate-100 text-slate-800',
            title: entry.agent,
            sub: 'Specialized Verification Node',
          };
          const Icon = config.icon;
          const isChief = entry.agent === 'Chief Evaluator';

          return (
            <div
              key={idx}
              className={`p-3.5 rounded-xl border transition-all ${config.color} ${
                isChief ? 'shadow-md border-emerald-300' : 'shadow-xs'
              }`}
            >
              <div className="flex items-start justify-between gap-2 mb-1.5">
                <div className="flex items-center gap-2">
                  <div
                    className={`p-1.5 rounded-lg ${
                      isChief ? 'bg-emerald-600 text-white' : 'bg-white shadow-xs text-slate-700'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                  </div>
                  <div>
                    <h5 className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                      {entry.agent}
                      {isChief && (
                        <span className="text-[9px] uppercase tracking-wider font-extrabold px-1.5 py-0.2 rounded bg-emerald-700 text-white">
                          Synthesizer
                        </span>
                      )}
                    </h5>
                    <p className="text-[10px] text-slate-500">{config.sub}</p>
                  </div>
                </div>
                <div>{getVerdictBadge(entry.verdict)}</div>
              </div>

              <p className="text-xs leading-relaxed text-slate-700 pl-8 font-sans font-normal">
                {entry.message}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
