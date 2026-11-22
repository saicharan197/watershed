import React, { useEffect, useRef } from 'react';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import { Layers, RefreshCw, ZoomIn, ZoomOut, Compass } from 'lucide-react';

/**
 * WatershedMap
 * MapLibre GL JS map using free Carto Positron or Dark Matter basemap tiles.
 * Renders Green, Yellow, and Red color-coded intervention markers.
 * Clicking a marker selects the intervention, flies smoothly to its coordinates,
 * and highlights it with a pulsing animation ring.
 */

// Carto Positron Style (Clean high-contrast government GIS cartography)
const MAP_STYLE_POSITRON = 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json';
const MAP_STYLE_DARK = 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json';

// Center on the Karnataka micro-watershed cluster (Chitradurga / Deccan zone)
const DEFAULT_CENTER = [76.3982, 14.2262];
const DEFAULT_ZOOM = 12.8;

export default function WatershedMap({
  interventions,
  selectedAsset,
  onSelectAsset,
  activeFilter
}) {
  const mapContainerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef([]);

  // Initialize MapLibre GL Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    const map = new maplibregl.Map({
      container: mapContainerRef.current,
      style: MAP_STYLE_POSITRON,
      center: DEFAULT_CENTER,
      zoom: DEFAULT_ZOOM,
      pitch: 35,
      bearing: -10,
      attributionControl: false,
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: true, showZoom: true }), 'bottom-right');
    mapRef.current = map;

    return () => {
      map.remove();
    };
  }, []);

  // Update Markers when interventions or selectedAsset change
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Clear existing markers
    markersRef.current.forEach(m => m.remove());
    markersRef.current = [];

    // Filter interventions according to active status tab
    const filtered = (interventions || []).filter(item => {
      if (activeFilter === 'ALL') return true;
      return (item.status_color || '').toUpperCase() === activeFilter;
    });

    filtered.forEach(item => {
      const isSelected = selectedAsset && (selectedAsset.id === item.id || selectedAsset.intervention_id === item.id);
      const status = (item.status_color || 'YELLOW').toUpperCase();

      // Marker element creation
      const el = document.createElement('div');
      el.className = 'group relative cursor-pointer';

      // Pin styling based on status color
      let bgColor = '#10b981'; // Green
      let strokeColor = '#047857';
      let statusLabel = 'VERIFIED';

      if (status === 'RED') {
        bgColor = '#ef4444';
        strokeColor = '#b91c1c';
        statusLabel = 'FRAUD';
      } else if (status === 'YELLOW') {
        bgColor = '#f59e0b';
        strokeColor = '#d97706';
        statusLabel = 'REVIEW';
      }

      el.innerHTML = `
        <div class="relative flex items-center justify-center ${isSelected ? 'marker-selected scale-125' : 'hover:scale-115'} transition-transform duration-200">
          <div style="background-color: ${bgColor}; border: 2.5px solid #ffffff; box-shadow: 0 4px 12px rgba(0,0,0,0.25);" 
               class="w-8 h-8 rounded-full flex items-center justify-center text-white font-mono font-bold text-[10px]">
            ${item.final_confidence_score !== undefined ? item.final_confidence_score : '50'}
          </div>
          <div style="border-top: 5px solid ${bgColor}; border-left: 4px solid transparent; border-right: 4px solid transparent;" 
               class="absolute -bottom-1 w-0 h-0"></div>
        </div>
      `;

      el.addEventListener('click', (e) => {
        e.stopPropagation();
        onSelectAsset(item);
        map.flyTo({
          center: [item.longitude, item.latitude],
          zoom: 14.2,
          speed: 1.2,
          curve: 1.4,
          essential: true
        });
      });

      const marker = new maplibregl.Marker({ element: el })
        .setLngLat([item.longitude, item.latitude])
        .addTo(map);

      markersRef.current.push(marker);
    });
  }, [interventions, selectedAsset, activeFilter, onSelectAsset]);

  // Smooth fly-to when selectedAsset changes externally
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !selectedAsset) return;

    map.flyTo({
      center: [selectedAsset.longitude, selectedAsset.latitude],
      zoom: 14.2,
      speed: 1.2,
      curve: 1.4,
      essential: true
    });
  }, [selectedAsset]);

  const resetView = () => {
    if (mapRef.current) {
      mapRef.current.flyTo({
        center: DEFAULT_CENTER,
        zoom: DEFAULT_ZOOM,
        pitch: 35,
        bearing: -10,
        speed: 1.0,
      });
    }
  };

  return (
    <div className="relative w-full h-full">
      <div ref={mapContainerRef} className="w-full h-full" />

      {/* FLOATING MAP CONTROLS & LEGEND */}
      <div className="absolute top-4 left-4 z-10 flex flex-col gap-2">
        {/* Reset View Button */}
        <button
          onClick={resetView}
          className="bg-white/95 backdrop-blur-xs text-slate-700 hover:text-slate-900 px-3 py-2 rounded-xl shadow-lg border border-slate-200/80 text-xs font-bold flex items-center gap-2 hover:bg-white transition"
          title="Reset map view to Karnataka watershed center"
        >
          <RefreshCw className="w-3.5 h-3.5 text-emerald-600" />
          <span>Reset Karnataka View</span>
        </button>

        {/* Floating Map Legend */}
        <div className="bg-white/95 backdrop-blur-xs p-3 rounded-xl shadow-lg border border-slate-200/80 text-xs space-y-2">
          <span className="font-bold text-[10px] uppercase tracking-wider text-slate-500 block">
            Verification Legend
          </span>
          <div className="space-y-1.5 font-medium text-[11px]">
            <div className="flex items-center gap-2 text-emerald-800">
              <span className="w-3 h-3 rounded-full bg-emerald-500 border border-white shadow-xs"></span>
              <span>Auto-Verified (Score: 85–100)</span>
            </div>
            <div className="flex items-center gap-2 text-amber-800">
              <span className="w-3 h-3 rounded-full bg-amber-500 border border-white shadow-xs"></span>
              <span>Desk Review (Score: 40–84)</span>
            </div>
            <div className="flex items-center gap-2 text-rose-800">
              <span className="w-3 h-3 rounded-full bg-rose-500 border border-white shadow-xs"></span>
              <span>Fraud Flagged (Score: 0–39)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
