# Pramaan (प्रमाण) — Multi-Agent Geospatial Copilot

**Smart India Hackathon (SIH 2026) | Problem Statement SIH26015**
*Interpreting Geo-Coded Images for Watershed Outcomes under WDC-PMKSY 2.0*

---

## 🏛️ Executive Architecture
**Pramaan** is a multi-agent geospatial intelligence middleware paired with a Proof-of-Concept Admin Decision Dashboard. It validates ground-truth field claims submitted via the **Drishti** mobile app and provides audit analytics for the **Srishti/Bhuvan** web portal.

### 🤖 Multi-Agent LangGraph Pipeline (`backend/graph/workflow.py`)
1. **Zero-Shot Vision Agent (`gemini-2.5-flash`)**: Evaluates construction quality, civil structures (masonry check dam, earthen pond, gully plug), and surface water impoundment.
2. **Topography & Drainage Agent (PostGIS DEM)**: Queries terrain slope (degrees) and distance to nearest natural drainage line (`ST_DWithin`, `ST_Distance`). Flags mountain ridges (>15° slope) with zero natural catchment.
3. **Earth Observation Agent (GEE Sentinel-2 + Sentinel-1 SAR)**: Computes 30-day median NDWI and NDVI before vs. after construction in a 100m buffer. Automatically activates **Sentinel-1 C-band SAR radar backscatter (VV band)** fallback when monsoon clouds block optical pixels.
4. **Climate Normalization Agent (GEE CHIRPS Daily Rainfall)**: Analyzes 7-day rainfall events to distinguish transient monsoon rain puddles from authentic permanent civil water harvesting structures.
5. **Chief Evaluator (`gemini-2.5-flash`)**: Synthesizes cross-sensor telemetry, resolves contradictions (e.g. valid concrete dam photo + 34° mountain ridge = **RED / GPS Spoofing Fraud**), and signs final funding verdicts.

---

## 📁 Repository Structure
```
pramaan/
├── docker-compose.yml          # PostGIS container + init SQL
├── README.md                   # Complete architectural guide & run instructions
├── backend/
│   ├── .env                    # Configured environment variables (GEMINI_API_KEY, toggles)
│   ├── .env.example
│   ├── requirements.txt
│   ├── main.py                 # FastAPI application + CORS + endpoints
│   ├── db/
│   │   ├── init.sql            # PostGIS schema (interventions, dem_zones, drainage_lines) + seed data
│   │   └── database.py         # Live psycopg2 connection pool + fallback
│   ├── data/
│   │   ├── seed_mock_data.py   # 15 realistic Karnataka watershed cases
│   │   └── mock_bhuvan_data.csv
│   ├── agents/
│   │   ├── vision_agent.py     # Gemini 2.5 Flash VLM
│   │   ├── topo_agent.py       # PostGIS DEM slope & stream thalweg validation
│   │   ├── satellite_agent.py  # Sentinel-2 NDWI/NDVI + Sentinel-1 SAR radar fallback
│   │   └── climate_agent.py    # CHIRPS daily precipitation normalization
│   └── graph/
│       └── workflow.py         # LangGraph StateGraph (Parallel agents -> Chief Evaluator)
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.jsx             # Top KPI ribbon, search toolbar, layout orchestrator
        ├── components/
        │   ├── WatershedMap.jsx         # MapLibre GL map with Carto Positron tiles & pins
        │   ├── InspectionDrawer.jsx     # Slide-over drawer with scores, photo, and tabs
        │   ├── AgentDebateLog.jsx       # Multi-agent chat UI with verdict pills
        │   ├── EcologicalChart.jsx      # Recharts NDWI/NDVI lines vs CHIRPS rainfall bars
        │   └── DrishtiSimulatorModal.jsx # 1-click hackathon test presets & mobile upload
        └── api/
            └── client.js       # Backend communication client
```

---

## 🚀 Step-by-Step Run Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- (Optional) Docker Desktop for PostGIS

---

### Step 1: (Optional) Launch PostGIS with Docker
If Docker is installed and running on your system:
```bash
cd pramaan
docker compose up -d
```
> *Note: If Docker is offline, Pramaan's built-in resilient mock geospatial engine activates automatically without crashing (`USE_MOCK_POSTGIS=true`).*

---

### Step 2: Start the FastAPI Backend
Open a terminal and execute:
```bash
cd pramaan/backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
- API Docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`
- Interventions API: `http://localhost:8000/api/interventions`

---

### Step 3: Start the React Frontend Dashboard
Open a second terminal and execute:
```bash
cd pramaan/frontend
npm run dev
```
Open your browser at `http://localhost:5173`.

---

## 🧪 Testing Live Hackathon Fraud Scenarios
Click the **"Simulate Drishti Upload"** button in the top navigation bar to trigger any of the 4 pre-configured test scenarios:

1. **Preset 1: Authentic Valley Check Dam (GREEN — Auto-Verified)**
   - **Coordinates**: `14.2262° N, 76.3982° E` (Slope 2.4°, in stream thalweg)
   - **Verdict**: Score ~95, **Approve Funds**.
2. **Preset 2: Mountain Ridge Geotag Spoofing (RED — Flag for Audit)**
   - **Coordinates**: `14.2450° N, 76.3750° E` (34.2° mountain ridge slope, 420m away from stream)
   - **Verdict**: Score ~12, **Flag for Field Audit**.
3. **Preset 3: Monsoon Puddle Fraud (RED — Flag for Audit)**
   - **Coordinates**: `14.2218° N, 76.3918° E` (142mm rainfall storm event; moisture disappears within 6 days)
   - **Verdict**: Score ~22, **Flag for Field Audit**.
4. **Preset 4: Cloud-Covered Farm Pond (YELLOW — Desk Review)**
   - **Coordinates**: `14.2298° N, 76.3942° E` (78% optical cloud cover; triggers Sentinel-1 SAR radar)
   - **Verdict**: Score ~71, **Flag for Desk Review**.
