import React from 'react';
import {
  ResponsiveContainer,
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ReferenceLine,
  CartesianGrid
} from 'recharts';
import { Activity, Droplet, Sprout, CloudRain } from 'lucide-react';

/**
 * EcologicalChart
 * Plots Sentinel-2 NDWI (Water Index) and NDVI (Vegetation Index) lines
 * against CHIRPS Daily/Monthly Precipitation bars over a 6-month timeline.
 * Highlights the intervention construction date with a vertical reference line.
 */
export default function EcologicalChart({ data, dateBuilt, statusColor }) {
  if (!data || data.length === 0) {
    return (
      <div className="p-6 text-center text-slate-400 bg-slate-50 rounded-xl border border-dashed border-slate-200">
        <Activity className="w-8 h-8 mx-auto mb-2 opacity-50" />
        <p className="text-sm font-medium">No 6-month time-series telemetry available.</p>
      </div>
    );
  }

  // Custom high-contrast tooltip
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const ndwi = payload.find(p => p.dataKey === 'ndwi')?.value;
      const ndvi = payload.find(p => p.dataKey === 'ndvi')?.value;
      const rain = payload.find(p => p.dataKey === 'rainfall_mm')?.value;

      return (
        <div className="bg-slate-900 text-white p-3 rounded-lg shadow-xl border border-slate-700 text-xs space-y-1.5 font-sans min-w-[160px]">
          <p className="font-semibold text-slate-200 border-b border-slate-800 pb-1">{label}</p>
          <div className="flex items-center justify-between text-sky-400">
            <span className="flex items-center gap-1"><Droplet className="w-3 h-3" /> NDWI (Water):</span>
            <span className="font-mono font-bold">{ndwi !== undefined ? (ndwi > 0 ? `+${ndwi}` : ndwi) : '--'}</span>
          </div>
          <div className="flex items-center justify-between text-emerald-400">
            <span className="flex items-center gap-1"><Sprout className="w-3 h-3" /> NDVI (Biomass):</span>
            <span className="font-mono font-bold">{ndvi !== undefined ? ndvi : '--'}</span>
          </div>
          <div className="flex items-center justify-between text-indigo-300">
            <span className="flex items-center gap-1"><CloudRain className="w-3 h-3" /> CHIRPS Rain:</span>
            <span className="font-mono font-bold">{rain !== undefined ? `${rain} mm` : '--'}</span>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Ecological Proof Timeline (6-Month Delta)
          </h4>
          <p className="text-[11px] text-slate-400 mt-0.5">
            Normalized Sentinel-2 Surface Reflectance vs CHIRPS Rainfall
          </p>
        </div>
        <div className="flex items-center gap-3 text-[11px]">
          <span className="flex items-center gap-1 text-sky-700 font-medium">
            <span className="w-2.5 h-2.5 rounded-full bg-sky-500"></span> NDWI
          </span>
          <span className="flex items-center gap-1 text-emerald-700 font-medium">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> NDVI
          </span>
          <span className="flex items-center gap-1 text-indigo-700 font-medium">
            <span className="w-2.5 h-2.5 rounded-sm bg-indigo-300"></span> Rainfall
          </span>
        </div>
      </div>

      <div className="h-56 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
            <XAxis
              dataKey="month"
              tick={{ fontSize: 10, fill: '#64748b' }}
              axisLine={{ stroke: '#e2e8f0' }}
              tickLine={false}
            />
            {/* Left Axis: NDWI & NDVI (-0.4 to +1.0) */}
            <YAxis
              yAxisId="left"
              domain={[-0.4, 0.8]}
              tick={{ fontSize: 10, fill: '#64748b' }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => v.toFixed(1)}
            />
            {/* Right Axis: Rainfall mm (0 to 200mm) */}
            <YAxis
              yAxisId="right"
              orientation="right"
              domain={[0, 200]}
              tick={{ fontSize: 10, fill: '#818cf8' }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => `${v}mm`}
            />
            <Tooltip content={<CustomTooltip />} />

            {/* CHIRPS Rainfall Bars */}
            <Bar
              yAxisId="right"
              dataKey="rainfall_mm"
              fill="#c7d2fe"
              radius={[4, 4, 0, 0]}
              barSize={20}
              name="Rainfall (mm)"
            />

            {/* Construction Date Marker */}
            <ReferenceLine
              yAxisId="left"
              x="Month 0 (Built)"
              stroke="#e11d48"
              strokeDasharray="4 4"
              strokeWidth={1.5}
              label={{
                value: 'Built',
                fill: '#e11d48',
                fontSize: 10,
                position: 'top',
                fontWeight: 600
              }}
            />

            {/* Sentinel-2 NDWI Line */}
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="ndwi"
              stroke="#0284c7"
              strokeWidth={2.5}
              dot={{ r: 3, fill: '#0284c7', strokeWidth: 1.5, stroke: '#ffffff' }}
              activeDot={{ r: 5 }}
              name="NDWI (Water)"
            />

            {/* Sentinel-2 NDVI Line */}
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="ndvi"
              stroke="#10b981"
              strokeWidth={2.5}
              dot={{ r: 3, fill: '#10b981', strokeWidth: 1.5, stroke: '#ffffff' }}
              activeDot={{ r: 5 }}
              name="NDVI (Biomass)"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-2.5 pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
        <span className="font-mono">Date Built: <strong className="text-slate-700">{dateBuilt}</strong></span>
        <span>
          {statusColor === 'GREEN' ? (
            <span className="text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              ✓ Sustained Water Retention
            </span>
          ) : statusColor === 'RED' ? (
            <span className="text-rose-700 font-semibold bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
              ✗ Negative Hydrological Delta
            </span>
          ) : (
            <span className="text-amber-700 font-semibold bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
              ⚠ Inconclusive / Pending Review
            </span>
          )}
        </span>
      </div>
    </div>
  );
}
