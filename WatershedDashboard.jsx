import React, { useState, useEffect, useRef } from 'react';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';

/**
 * High-Tech Government Watershed Surveillance & Validation Dashboard
 * Built with React, Tailwind CSS, and MapLibre GL JS.
 */

// CartoDB Dark Matter basemap (Free, high-contrast tactical styling)
const MAP_STYLE = 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json';

// Curated mock watershed interventions matching Bhuvan dataset
const INITIAL_ASSETS = [
  {
    id: 'BHU-WS-001',
    type: 'Check Dam',
    lat: 17.55120,
    lon: 73.85240,
    date: '2023-01-15',
    image_url: 'https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80',
    status_color: 'Green',
    final_confidence_score: 94,
    agent_debate_log: `[Vision Agent]: I analyzed the high-resolution field photograph. Concrete check dam structure detected with 92% confidence. Active water impoundment visible.
[Topo Agent]: Verified against PostGIS DEM. Coordinate sits in a natural 2nd-order stream bed with a gentle 3.2° valley slope. Ideal water harvesting catchment.
[Satellite Agent]: Sentinel-2 surface reflectance confirms pre/post hydrological change. Median NDWI increased by +0.38 within the 100m buffer zone.
[Chief Evaluator]: Perfect tripartite alignment across visual, topographic, and satellite sensors. Structure verified as authentic and functional. Ruling: GREEN.`
  },
  {
    id: 'BHU-WS-013',
    type: 'Check Dam',
    lat: 17.57500,
    lon: 73.83200,
    date: '2023-02-14',
    image_url: 'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80',
    status_color: 'Red',
    final_confidence_score: 12,
    agent_debate_log: `[Vision Agent]: Inspected field image. Identified a concrete check dam with 86% confidence.
[Topo Agent]: CRITICAL CONTRADICTION! The DEM indicates this point is on a 36.5° steep knife-edge mountain ridge. Zero upstream drainage basin exists. Water impoundment is physically impossible here.
[Satellite Agent]: Sentinel-2 and Sentinel-1 SAR analysis show negative water delta (ΔNDWI = -0.04). No moisture pooling observed.
[Chief Evaluator]: Severe spatial fraud alert. The field photograph does not match the topographic reality of this coordinate. Likely geotag spoofing or misplaced entry. Ruling: RED.`
  },
  {
    id: 'BHU-WS-008',
    type: 'Farm Pond',
    lat: 17.55680,
    lon: 73.85750,
    date: '2023-08-12',
    image_url: 'https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80',
    status_color: 'Yellow',
    final_confidence_score: 61,
    agent_debate_log: `[Vision Agent]: Detected excavation perimeter and berm indicative of a farm pond with 74% confidence.
[Topo Agent]: Slope is 2.3° within a low-lying valley agricultural basin. Topography is suitable.
[Satellite Agent]: Heavy monsoon cloud cover obscured Sentinel-2 optical scenes. Sentinel-1 SAR fallback shows moderate VV backscatter (-13.2 dB), inconclusive for deep open water.
[Chief Evaluator]: Topography and ground imagery are positive, but satellite confirmation remains inconclusive due to persistent cloud cover. Marked for ground audit. Ruling: YELLOW.`
  }
];

export default function WatershedDashboard() {
  const mapContainerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef([]);

  const [assets, setAssets] = useState(INITIAL_ASSETS);
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [apiConnected, setApiConnected] = useState(false);

  // Initialize MapLibre GL Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: MAP_STYLE,
      center: [73.8524, 17.5550],
      zoom: 12.8,
      pitch: 45,
      bearing: -15,
      attributionControl: false
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-left');

    map.on('load', () => {
      mapRef.current = map;
      renderMarkers(assets, map);
    });

    return () => {
      map.remove();
    };
  }, []);

  // Update map markers whenever assets change
  const renderMarkers = (assetList, mapInstance = mapRef.current) => {
    if (!mapInstance) return;

    // Clear existing markers
    markersRef.current.forEach(m => m.remove());
    markersRef.current = [];

    assetList.forEach((asset) => {
      const el = document.createElement('div');
      el.className = 'group relative cursor-pointer';

      // Status color styles
      const colorMap = {
        Green: {
          bg: 'bg-emerald-500',
          ring: 'border-emerald-400',
          glow: 'shadow-[0_0_20px_#10b981]',
          ping: 'bg-emerald-400'
        },
        Yellow: {
          bg: 'bg-amber-500',
          ring: 'border-amber-400',
          glow: 'shadow-[0_0_20px_#f59e0b]',
          ping: 'bg-amber-400'
        },
        Red: {
          bg: 'bg-rose-600',
          ring: 'border-rose-400',
          glow: 'shadow-[0_0_20px_#f43f5e]',
          ping: 'bg-rose-500'
        }
      };

      const c = colorMap[asset.status_color] || colorMap.Yellow;

      el.innerHTML = `
        <div class="relative flex items-center justify-center">
          <span class="absolute inline-flex h-8 w-8 animate-ping rounded-full ${c.ping} opacity-40"></span>
          <div class="relative flex h-6 w-6 items-center justify-center rounded-full ${c.bg} ${c.glow} border-2 border-white/80 transition-transform duration-200 group-hover:scale-125">
            <div class="h-2 w-2 rounded-full bg-white"></div>
          </div>
          <div class="absolute -bottom-7 whitespace-nowrap rounded bg-slate-950/90 px-2 py-0.5 text-[10px] font-mono font-bold tracking-wider text-cyan-300 shadow border border-cyan-500/30 backdrop-blur opacity-0 group-hover:opacity-100 transition-opacity">
            ${asset.id} | ${asset.status_color.toUpperCase()}
          </div>
        </div>
      `;

      el.addEventListener('click', () => {
        handleSelectAsset(asset);
      });

      const marker = new maplibregl.Marker({ element: el })
        .setLngLat([asset.lon, asset.lat])
        .addTo(mapInstance);

      markersRef.current.push(marker);
    });
  };

  // Select an asset and fly to it
  const handleSelectAsset = (asset) => {
    setSelectedAsset(asset);
    setIsSidebarOpen(true);

    if (mapRef.current) {
      mapRef.current.flyTo({
        center: [asset.lon, asset.lat],
        zoom: 14.5,
        speed: 1.2,
        curve: 1.4,
        pitch: 50,
        essential: true
      });
    }
  };

  // Trigger evaluation from FastAPI backend with graceful fallback
  const evaluateWithBackend = async (assetToTest) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/evaluate_asset', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          lat: assetToTest.lat,
          lon: assetToTest.lon,
          image_url: assetToTest.image_url,
          date: assetToTest.date
        })
      });

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

      const data = await response.json();
      setApiConnected(true);

      const updatedAsset = {
        ...assetToTest,
        status_color: data.status_color,
        final_confidence_score: data.final_confidence_score,
        agent_debate_log: data.agent_debate_log
      };

      setAssets(prev => prev.map(a => a.id === updatedAsset.id ? updatedAsset : a));
      setSelectedAsset(updatedAsset);
      renderMarkers(assets.map(a => a.id === updatedAsset.id ? updatedAsset : a));
    } catch (err) {
      console.warn('[Dashboard] FastAPI backend offline or blocked. Using simulated agent state.', err);
      setApiConnected(false);
      handleSelectAsset(assetToTest);
    } finally {
      setLoading(false);
    }
  };

  // Parse speaker transcripts into structured chat bubbles
  const parseDebateLog = (rawLog) => {
    if (!rawLog) return [];
    return rawLog
      .split('\n')
      .map(line => line.trim())
      .filter(line => line.length > 0)
      .map((line, idx) => {
        const match = line.match(/^\[(.*?)\]:\s*(.*)$/);
        if (match) {
          return { id: idx, speaker: match[1], text: match[2] };
        }
        return { id: idx, speaker: 'System Notice', text: line };
      });
  };

  // Speaker theme styling
  const getSpeakerStyle = (speaker) => {
    if (speaker.includes('Vision')) {
      return {
        badge: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40',
        bubble: 'bg-cyan-950/30 border-cyan-500/30 text-cyan-100',
        avatar: '📸',
        tag: 'COMPUTER VISION'
      };
    }
    if (speaker.includes('Topo')) {
      return {
        badge: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
        bubble: 'bg-emerald-950/30 border-emerald-500/30 text-emerald-100',
        avatar: '⛰️',
        tag: 'POSTGIS DEM'
      };
    }
    if (speaker.includes('Satellite')) {
      return {
        badge: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/40',
        bubble: 'bg-indigo-950/30 border-indigo-500/30 text-indigo-100',
        avatar: '🛰️',
        tag: 'SENTINEL-2 / SAR'
      };
    }
    return {
      badge: 'bg-amber-500/25 text-amber-300 border-amber-500/50',
      bubble: 'bg-amber-950/40 border-amber-500/40 text-amber-100',
      avatar: '⚖️',
      tag: 'CHIEF AUDITOR RULING'
    };
  };

  return (
    <div className="relative h-screen w-screen overflow-hidden bg-slate-950 font-sans text-slate-100 select-none">
      {/* =====================================================================
          TOP HIGH-TECH HUD NAVIGATION BAR
      ===================================================================== */}
      <header className="absolute top-0 left-0 right-0 z-20 flex h-16 items-center justify-between border-b border-cyan-500/20 bg-slate-950/85 px-6 backdrop-blur-md">
        <div className="flex items-center space-x-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-cyan-500/40 bg-cyan-950/40 shadow-[0_0_15px_rgba(6,182,212,0.25)]">
            <span className="text-xl">🛰️</span>
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-mono text-xs font-semibold tracking-widest text-cyan-400">ISRO / BHUVAN GEOSPATIAL SURVEILLANCE</span>
              <span className="inline-block h-1.5 w-1.5 rounded-full bg-cyan-400 animate-ping"></span>
            </div>
            <h1 className="text-sm font-bold tracking-wider text-slate-100 uppercase">
              Autonomous Watershed Intervention Audit System
            </h1>
          </div>
        </div>

        {/* Telemetry quick stats */}
        <div className="hidden md:flex items-center space-x-6 font-mono text-xs">
          <div className="flex items-center space-x-2 rounded border border-slate-800 bg-slate-900/60 px-3 py-1.5">
            <span className="h-2 w-2 rounded-full bg-emerald-400"></span>
            <span className="text-slate-400">DEM POSTGIS:</span>
            <span className="text-emerald-400 font-bold">ONLINE</span>
          </div>
          <div className="flex items-center space-x-2 rounded border border-slate-800 bg-slate-900/60 px-3 py-1.5">
            <span className="h-2 w-2 rounded-full bg-cyan-400"></span>
            <span className="text-slate-400">GEE SENTINEL:</span>
            <span className="text-cyan-400 font-bold">READY</span>
          </div>
          <div className="flex items-center space-x-2 rounded border border-slate-800 bg-slate-900/60 px-3 py-1.5">
            <span className={`h-2 w-2 rounded-full ${apiConnected ? 'bg-emerald-400' : 'bg-amber-400'}`}></span>
            <span className="text-slate-400">API (PORT 8000):</span>
            <span className={apiConnected ? 'text-emerald-400 font-bold' : 'text-amber-400 font-bold'}>
              {apiConnected ? 'CONNECTED' : 'STANDALONE MODE'}
            </span>
          </div>
        </div>
      </header>

      {/* =====================================================================
          FULL-SCREEN MAPLIBRE CONTAINER
      ===================================================================== */}
      <div ref={mapContainerRef} className="absolute inset-0 h-full w-full" />

      {/* Crosshair grid watermark overlay */}
      <div className="pointer-events-none absolute inset-0 z-10 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-transparent via-slate-950/20 to-slate-950/70" />

      {/* Tactical Map Overlay Quick-Switcher */}
      <div className="absolute bottom-6 left-6 z-20 flex flex-col space-y-2">
        <div className="rounded-lg border border-cyan-500/30 bg-slate-950/90 p-3 shadow-2xl backdrop-blur-md">
          <div className="mb-2 font-mono text-[11px] font-bold tracking-wider text-cyan-400 uppercase">
            Surveillance Targets ({assets.length})
          </div>
          <div className="flex flex-col space-y-1.5">
            {assets.map(asset => {
              const isSelected = selectedAsset?.id === asset.id;
              const colorDot = asset.status_color === 'Green' ? 'bg-emerald-400' : asset.status_color === 'Red' ? 'bg-rose-500' : 'bg-amber-400';
              return (
                <button
                  key={asset.id}
                  onClick={() => handleSelectAsset(asset)}
                  className={`flex items-center justify-between rounded px-3 py-2 text-left font-mono text-xs transition-all ${
                    isSelected
                      ? 'border border-cyan-400/60 bg-cyan-950/60 text-cyan-200'
                      : 'border border-slate-800 bg-slate-900/50 text-slate-300 hover:border-slate-700 hover:bg-slate-800/60'
                  }`}
                >
                  <div className="flex items-center space-x-2.5">
                    <span className={`h-2 w-2 rounded-full ${colorDot}`}></span>
                    <span className="font-bold">{asset.id}</span>
                    <span className="text-[10px] text-slate-400">({asset.type})</span>
                  </div>
                  <span className="text-[10px] font-semibold text-slate-400">
                    {asset.status_color.toUpperCase()}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* =====================================================================
          SLIDING RIGHT DRAWER / SIDEBAR
      ===================================================================== */}
      <aside
        className={`absolute top-16 right-0 bottom-0 z-30 w-full sm:w-[480px] lg:w-[520px] transform border-l border-cyan-500/30 bg-slate-950/95 shadow-[-20px_0_50px_rgba(0,0,0,0.85)] backdrop-blur-xl transition-transform duration-300 ease-in-out ${
          isSidebarOpen && selectedAsset ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        {selectedAsset && (
          <div className="flex h-full flex-col overflow-hidden">
            {/* Drawer Header */}
            <div className="flex items-center justify-between border-b border-cyan-500/20 bg-slate-900/60 px-6 py-4">
              <div>
                <div className="flex items-center space-x-2">
                  <span className="rounded bg-cyan-950 px-2 py-0.5 font-mono text-[10px] font-bold text-cyan-400 border border-cyan-500/40">
                    INTERVENTION DOSSIER
                  </span>
                  <span className="font-mono text-xs text-slate-400">{selectedAsset.id}</span>
                </div>
                <h2 className="mt-1 text-lg font-bold tracking-wide text-white">
                  {selectedAsset.type} Audit Report
                </h2>
              </div>
              <button
                onClick={() => setIsSidebarOpen(false)}
                className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-700 bg-slate-800/60 text-slate-400 transition hover:border-rose-500/60 hover:bg-rose-950/40 hover:text-rose-300"
              >
                ✕
              </button>
            </div>

            {/* Scrollable Content Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 custom-scrollbar">
              {/* Telemetry Strip */}
              <div className="grid grid-cols-3 gap-2 font-mono text-[11px]">
                <div className="rounded border border-slate-800 bg-slate-900/40 p-2.5">
                  <span className="text-slate-500 block">COORDINATES</span>
                  <span className="text-cyan-300 font-semibold">{selectedAsset.lat.toFixed(4)}, {selectedAsset.lon.toFixed(4)}</span>
                </div>
                <div className="rounded border border-slate-800 bg-slate-900/40 p-2.5">
                  <span className="text-slate-500 block">BUILT DATE</span>
                  <span className="text-cyan-300 font-semibold">{selectedAsset.date}</span>
                </div>
                <div className="rounded border border-slate-800 bg-slate-900/40 p-2.5">
                  <span className="text-slate-500 block">VERDICT</span>
                  <span
                    className={`font-bold ${
                      selectedAsset.status_color === 'Green'
                        ? 'text-emerald-400'
                        : selectedAsset.status_color === 'Red'
                        ? 'text-rose-400'
                        : 'text-amber-400'
                    }`}
                  >
                    {selectedAsset.status_color.toUpperCase()}
                  </span>
                </div>
              </div>

              {/* 1. Ground Photo Card with Tactical HUD overlay */}
              <div className="rounded-xl border border-cyan-500/25 bg-slate-900/40 p-4 shadow-lg">
                <div className="mb-2 flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-cyan-400 flex items-center gap-1.5">
                    <span>📷</span> GROUND-TRUTH FIELD IMAGE
                  </span>
                  <span className="font-mono text-[10px] text-slate-400">RESOLUTION: OPTICAL GEO-TAG</span>
                </div>
                <div className="relative overflow-hidden rounded-lg border border-slate-800 bg-black group">
                  <img
                    src={selectedAsset.image_url}
                    alt={selectedAsset.type}
                    className="h-44 w-full object-cover opacity-90 transition-transform duration-500 group-hover:scale-105"
                  />
                  {/* Tactical Reticle Overlay */}
                  <div className="pointer-events-none absolute inset-0 border border-cyan-500/20" />
                  <div className="pointer-events-none absolute top-2 left-2 font-mono text-[9px] text-cyan-400/80 bg-black/60 px-1.5 py-0.5 rounded">
                    LAT {selectedAsset.lat} | LON {selectedAsset.lon}
                  </div>
                  <div className="pointer-events-none absolute bottom-2 right-2 font-mono text-[9px] text-emerald-400/80 bg-black/60 px-1.5 py-0.5 rounded">
                    FOV: 100m BUFFER
                  </div>
                </div>
              </div>

              {/* 2. Confidence Score Gauge Card */}
              <div className="relative overflow-hidden rounded-xl border border-cyan-500/25 bg-gradient-to-br from-slate-900/70 to-slate-950 p-5 shadow-xl">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="font-mono text-[11px] font-bold tracking-wider text-cyan-400 uppercase">
                      CHIEF EVALUATOR SYNTHESIS
                    </span>
                    <h3 className="text-base font-bold text-white">Tri-Modal Confidence Score</h3>
                  </div>
                  <div
                    className={`flex items-baseline space-x-1 rounded-lg px-3 py-1 font-mono border ${
                      selectedAsset.status_color === 'Green'
                        ? 'border-emerald-500/50 bg-emerald-950/40 text-emerald-400 shadow-[0_0_15px_#10b981]'
                        : selectedAsset.status_color === 'Red'
                        ? 'border-rose-500/50 bg-rose-950/40 text-rose-400 shadow-[0_0_15px_#f43f5e]'
                        : 'border-amber-500/50 bg-amber-950/40 text-amber-400 shadow-[0_0_15px_#f59e0b]'
                    }`}
                  >
                    <span className="text-3xl font-black">{selectedAsset.final_confidence_score}</span>
                    <span className="text-xs font-semibold text-slate-400">/ 100</span>
                  </div>
                </div>

                {/* Progress Bar Gauge */}
                <div className="mt-4">
                  <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
                    <div
                      className={`h-full transition-all duration-700 ease-out ${
                        selectedAsset.status_color === 'Green'
                          ? 'bg-gradient-to-r from-emerald-600 to-emerald-400'
                          : selectedAsset.status_color === 'Red'
                          ? 'bg-gradient-to-r from-rose-600 to-rose-400'
                          : 'bg-gradient-to-r from-amber-600 to-amber-400'
                      }`}
                      style={{ width: `${selectedAsset.final_confidence_score}%` }}
                    />
                  </div>
                  <div className="mt-2 flex justify-between font-mono text-[10px] text-slate-400">
                    <span>0: COMPLETE ANOMALY</span>
                    <span>50: INCONCLUSIVE</span>
                    <span>100: VERIFIED VALID</span>
                  </div>
                </div>
              </div>

              {/* 3. Agent Debate Log (Chat-Bubble UI Section) */}
              <div className="space-y-3">
                <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                  <span className="font-mono text-xs font-bold tracking-wider text-cyan-400 flex items-center gap-2">
                    <span>💬</span> MULTI-AGENT DEBATE LOG
                  </span>
                  <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[9px] text-slate-300">
                    LANGGRAPH ORCHESTRATED
                  </span>
                </div>

                <div className="space-y-3 pt-1">
                  {parseDebateLog(selectedAsset.agent_debate_log).map(bubble => {
                    const style = getSpeakerStyle(bubble.speaker);
                    return (
                      <div
                        key={bubble.id}
                        className={`rounded-xl border p-3.5 backdrop-blur-md transition-all ${style.bubble}`}
                      >
                        <div className="mb-1.5 flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <span className="text-base">{style.avatar}</span>
                            <span className="font-mono text-xs font-bold tracking-wide">
                              {bubble.speaker}
                            </span>
                          </div>
                          <span className={`rounded border px-1.5 py-0.5 font-mono text-[9px] font-semibold ${style.badge}`}>
                            {style.tag}
                          </span>
                        </div>
                        <p className="text-xs leading-relaxed text-slate-200">
                          {bubble.text}
                        </p>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Bottom Actions Footer */}
            <div className="border-t border-cyan-500/20 bg-slate-900/80 p-4">
              <button
                disabled={loading}
                onClick={() => evaluateWithBackend(selectedAsset)}
                className="w-full flex items-center justify-center space-x-2 rounded-lg border border-cyan-500/50 bg-gradient-to-r from-cyan-600 to-blue-600 py-2.5 font-mono text-xs font-bold text-white shadow-[0_0_20px_rgba(6,182,212,0.3)] transition hover:from-cyan-500 hover:to-blue-500 disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                    <span>RUNNING LANGGRAPH EVALUATION...</span>
                  </>
                ) : (
                  <>
                    <span>⚡</span>
                    <span>TRIGGER RE-EVALUATION (POST /EVALUATE_ASSET)</span>
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </aside>
    </div>
  );
}

