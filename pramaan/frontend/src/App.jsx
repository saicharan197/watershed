import React, { useState, useEffect } from 'react';
import {
  ShieldCheck,
  Smartphone,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  IndianRupee,
  Search,
  Filter,
  Layers,
  Activity,
  FileText,
  ExternalLink,
  Info,
  Server
} from 'lucide-react';

import WatershedMap from './components/WatershedMap';
import InspectionDrawer from './components/InspectionDrawer';
import DrishtiSimulatorModal from './components/DrishtiSimulatorModal';
import { fetchInterventions, fetchStats, fetchHealth } from './api/client';

export default function App() {
  const [interventions, setInterventions] = useState([]);
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [isDrishtiModalOpen, setIsDrishtiModalOpen] = useState(false);
  const [activeFilter, setActiveFilter] = useState('ALL'); // 'ALL' | 'GREEN' | 'YELLOW' | 'RED'
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedAssetType, setSelectedAssetType] = useState('ALL');
  const [backendHealth, setBackendHealth] = useState({ status: 'checking' });
  const [stats, setStats] = useState({
    total_claims: 15,
    auto_verified_green: 8,
    desk_review_yellow: 3,
    fraud_flagged_red: 4,
    funds_protected_lakhs: 18.8,
  });

  // Load data on boot
  useEffect(() => {
    async function loadData() {
      const health = await fetchHealth();
      setBackendHealth(health);

      const items = await fetchInterventions();
      if (items && items.length > 0) {
        setInterventions(items);
        // Default select the first intervention for immediate inspection
        setSelectedAsset(items[0]);
      }

      const s = await fetchStats();
      if (s) {
        setStats(s);
      }
    }
    loadData();
  }, []);

  // Update dynamic stats when interventions list changes
  useEffect(() => {
    if (interventions.length > 0) {
      const green = interventions.filter((i) => i.status_color === 'GREEN').length;
      const yellow = interventions.filter((i) => i.status_color === 'YELLOW').length;
      const red = interventions.filter((i) => i.status_color === 'RED').length;
      const funds = interventions
        .filter((i) => i.status_color === 'RED')
        .reduce((acc, curr) => acc + (Number(curr.claimed_cost_lakhs) || 4.5), 0);

      setStats({
        total_claims: interventions.length,
        auto_verified_green: green,
        desk_review_yellow: yellow,
        fraud_flagged_red: red,
        funds_protected_lakhs: Math.round(funds * 10) / 10,
      });
    }
  }, [interventions]);

  // Handle new evaluation completed from Drishti simulator
  const handleEvaluationComplete = (newAsset) => {
    setInterventions((prev) => [newAsset, ...prev]);
    setSelectedAsset(newAsset);
  };

  // Filter interventions for the map & search
  const filteredInterventions = interventions.filter((item) => {
    // Status filter
    if (activeFilter !== 'ALL' && item.status_color !== activeFilter) return false;
    // Asset Type filter
    if (selectedAssetType !== 'ALL' && item.asset_type !== selectedAssetType) return false;
    // Search query
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchId = (item.id || item.intervention_id || '').toLowerCase().includes(q);
      const matchType = (item.asset_type || '').toLowerCase().includes(q);
      const matchTerrain = (item.terrain_type || '').toLowerCase().includes(q);
      if (!matchId && !matchType && !matchTerrain) return false;
    }
    return true;
  });

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-slate-100 font-sans">
      {/* 1. TOP GOVERNMENT HEADER */}
      <header className="bg-slate-900 text-white border-b border-slate-800 px-6 py-3 flex items-center justify-between shrink-0 shadow-md">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-700 flex items-center justify-center text-white shadow-md shadow-emerald-500/20 font-bold text-lg font-mono">
              प्र
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-extrabold tracking-tight text-white flex items-center gap-2">
                  Pramaan <span className="text-emerald-400">प्रमाण</span>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 font-normal">
                    WDC-PMKSY 2.0
                  </span>
                </h1>
              </div>
              <p className="text-[11px] text-slate-400 font-medium">
                Multi-Agent Geospatial Copilot • Problem Statement SIH26015 (SIH 2026)
              </p>
            </div>
          </div>
        </div>

        {/* Center / Right controls */}
        <div className="flex items-center gap-3">
          {/* Backend Status Indicator */}
          <div className="flex items-center gap-2 text-xs bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700">
            <span
              className={`w-2 h-2 rounded-full ${
                backendHealth.status === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'
              }`}
            />
            <span className="text-slate-300 font-medium text-[11px]">
              {backendHealth.status === 'healthy' ? 'FastAPI Connected' : 'Local Standalone Mode'}
            </span>
          </div>

          {/* Simulate Drishti Upload CTA */}
          <button
            onClick={() => setIsDrishtiModalOpen(true)}
            className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md shadow-emerald-600/30 flex items-center gap-2 transition transform active:scale-95"
          >
            <Smartphone className="w-4 h-4" />
            <span>Simulate Drishti Upload</span>
          </button>
        </div>
      </header>

      {/* 2. TOP KPI SUMMARY RIBBON */}
      <section className="bg-white border-b border-slate-200 px-6 py-2.5 flex items-center justify-between shrink-0 text-xs">
        <div className="flex items-center gap-6 overflow-x-auto py-1">
          {/* Total Claims */}
          <div className="flex items-center gap-2.5 pr-4 border-r border-slate-200">
            <div className="p-2 rounded-lg bg-slate-100 text-slate-700">
              <FileText className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Total Claims</span>
              <strong className="text-sm font-extrabold text-slate-900 font-mono">
                {stats.total_claims}
              </strong>
            </div>
          </div>

          {/* Auto-Verified (Green) */}
          <button
            onClick={() => setActiveFilter(activeFilter === 'GREEN' ? 'ALL' : 'GREEN')}
            className={`flex items-center gap-2.5 pr-4 border-r border-slate-200 text-left transition ${
              activeFilter === 'GREEN' ? 'opacity-100 ring-2 ring-emerald-500 rounded-lg p-1' : 'hover:opacity-80'
            }`}
          >
            <div className="p-2 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-200">
              <CheckCircle2 className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-emerald-700 block">Auto-Verified</span>
              <strong className="text-sm font-extrabold text-emerald-800 font-mono">
                {stats.auto_verified_green}
              </strong>
            </div>
          </button>

          {/* Desk Review (Yellow) */}
          <button
            onClick={() => setActiveFilter(activeFilter === 'YELLOW' ? 'ALL' : 'YELLOW')}
            className={`flex items-center gap-2.5 pr-4 border-r border-slate-200 text-left transition ${
              activeFilter === 'YELLOW' ? 'opacity-100 ring-2 ring-amber-500 rounded-lg p-1' : 'hover:opacity-80'
            }`}
          >
            <div className="p-2 rounded-lg bg-amber-50 text-amber-600 border border-amber-200">
              <AlertTriangle className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-amber-700 block">Desk Review</span>
              <strong className="text-sm font-extrabold text-amber-800 font-mono">
                {stats.desk_review_yellow}
              </strong>
            </div>
          </button>

          {/* Fraud Flagged (Red) */}
          <button
            onClick={() => setActiveFilter(activeFilter === 'RED' ? 'ALL' : 'RED')}
            className={`flex items-center gap-2.5 pr-4 border-r border-slate-200 text-left transition ${
              activeFilter === 'RED' ? 'opacity-100 ring-2 ring-rose-500 rounded-lg p-1' : 'hover:opacity-80'
            }`}
          >
            <div className="p-2 rounded-lg bg-rose-50 text-rose-600 border border-rose-200">
              <XCircle className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-rose-700 block">Fraud Flagged</span>
              <strong className="text-sm font-extrabold text-rose-800 font-mono">
                {stats.fraud_flagged_red}
              </strong>
            </div>
          </button>

          {/* Funds Protected */}
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-emerald-600 text-white shadow-xs">
              <IndianRupee className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-slate-500 block">Funds Protected</span>
              <strong className="text-sm font-extrabold text-emerald-700 font-mono">
                ₹{stats.funds_protected_lakhs} Lakhs
              </strong>
            </div>
          </div>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center gap-2">
          {/* Search Box */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search ID / type..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-8 pr-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-800 focus:outline-hidden focus:ring-1 focus:ring-emerald-500 w-36 focus:w-48 transition-all"
            />
          </div>

          {/* Asset Type Filter */}
          <select
            value={selectedAssetType}
            onChange={(e) => setSelectedAssetType(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-xs font-medium text-slate-700 focus:outline-hidden"
          >
            <option value="ALL">All Asset Types</option>
            <option value="Check Dam">Check Dam</option>
            <option value="Farm Pond">Farm Pond</option>
            <option value="Percolation Tank">Percolation Tank</option>
            <option value="Gully Plug">Gully Plug</option>
            <option value="Afforestation">Afforestation</option>
            <option value="Contour Trench">Contour Trench</option>
          </select>
        </div>
      </section>

      {/* 3. MAIN WORKSPACE (MAP & INSPECTION DRAWER) */}
      <main className="relative flex-1 w-full h-full overflow-hidden">
        <WatershedMap
          interventions={filteredInterventions}
          selectedAsset={selectedAsset}
          onSelectAsset={(asset) => setSelectedAsset(asset)}
          activeFilter={activeFilter}
        />

        {/* Inspection Drawer */}
        {selectedAsset && (
          <InspectionDrawer
            asset={selectedAsset}
            onClose={() => setSelectedAsset(null)}
          />
        )}

        {/* Drishti Simulator Modal */}
        <DrishtiSimulatorModal
          isOpen={isDrishtiModalOpen}
          onClose={() => setIsDrishtiModalOpen(false)}
          onEvaluationComplete={handleEvaluationComplete}
        />
      </main>
    </div>
  );
}
