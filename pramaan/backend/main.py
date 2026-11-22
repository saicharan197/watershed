#!/usr/bin/env python3
"""
backend/main.py
---------------
FastAPI Headless Intelligence Middleware for Pramaan.
Simulates ingestion from the Drishti mobile application and provides APIs
for the Srishti/Bhuvan Web Decision Dashboard.

Endpoints:
- GET /api/health: Health check and status
- GET /api/stats: Top KPI metrics (Claims, Verified, Review, Fraud, Funds Protected)
- GET /api/interventions: List of all 15 Karnataka seed interventions + live evaluations
- GET /api/interventions/{id}: Single intervention inspection detail
- POST /api/evaluate: Multipart form ingestion simulating Drishti mobile upload
"""

import os
import sys
import uuid
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

# Ensure root paths are in sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

load_dotenv()

# App imports
from data.seed_mock_data import load_all_cases, seed_mock_csv
from db.database import save_intervention, get_all_interventions, is_postgis_available
from graph.workflow import run_watershed_workflow

# Uploads directory
UPLOADS_DIR = BASE_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Pramaan — Multi-Agent Geospatial Copilot API",
    description="Headless intelligence middleware for WDC-PMKSY 2.0 watershed monitoring (SIH 2026 Problem SIH26015)",
    version="1.0.0"
)

# CORS Configuration for React (Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded field images statically
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")


# ==============================================================================
# STARTUP EVENT: SEED INITIAL KARNATAKA WATERSHED DATA
# ==============================================================================
@app.on_event("startup")
def startup_event():
    """Initializes seed dataset into database/in-memory store on boot."""
    print("[Startup] Initializing Pramaan Geospatial Middleware...")
    seed_mock_csv()
    initial_cases = load_all_cases()
    for case in initial_cases:
        save_intervention(case)
    print(f"[Startup] Pre-seeded {len(initial_cases)} Karnataka watershed intervention cases.")
    print(f"[Startup] PostGIS Status: {'CONNECTED' if is_postgis_available() else 'MOCK/IN-MEMORY (Graceful Fallback)'}")


# ==============================================================================
# API ENDPOINTS
# ==============================================================================
@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Pramaan Geospatial Copilot",
        "timestamp": datetime.utcnow().isoformat(),
        "postgis_active": is_postgis_available(),
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
        "version": "1.0.0"
    }


@app.get("/api/stats")
def get_kpi_stats():
    """Returns top KPI dashboard metrics."""
    interventions = get_all_interventions()
    total = len(interventions)
    green = sum(1 for i in interventions if i.get("status_color") == "GREEN")
    yellow = sum(1 for i in interventions if i.get("status_color") == "YELLOW")
    red = sum(1 for i in interventions if i.get("status_color") == "RED")

    # Estimated funds protected: Sum of claimed costs of RED (fraud) interventions
    funds_protected_lakhs = sum(
        float(i.get("claimed_cost_lakhs", 4.5))
        for i in interventions
        if i.get("status_color") == "RED"
    )

    return {
        "total_claims": total,
        "auto_verified_green": green,
        "desk_review_yellow": yellow,
        "fraud_flagged_red": red,
        "funds_protected_lakhs": round(funds_protected_lakhs, 1),
    }


@app.get("/api/interventions")
def list_interventions():
    """Returns list of all watershed interventions with scores and statuses."""
    items = get_all_interventions()
    return items


@app.get("/api/interventions/{intervention_id}")
def get_intervention_detail(intervention_id: str):
    """Retrieves full evaluation details for a specific intervention."""
    items = get_all_interventions()
    for item in items:
        if item.get("id") == intervention_id or item.get("intervention_id") == intervention_id:
            return item
    raise HTTPException(status_code=404, detail="Intervention not found")


@app.post("/api/evaluate")
def evaluate_intervention(
    asset_type: str = Form("Check Dam"),
    latitude: float = Form(...),
    longitude: float = Form(...),
    date_built: str = Form("2023-01-15"),
    image: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None)
):
    """
    Simulates live field upload from Drishti mobile application.
    Executes the multi-agent LangGraph pipeline and persists the synthesized verdict.
    """
    int_id = f"DRISHTI-{uuid.uuid4().hex[:6].upper()}"

    # Handle image file storage or URL
    saved_image_path = ""
    public_image_url = ""

    if isinstance(image, UploadFile) and image.filename:
        file_ext = Path(image.filename).suffix or ".jpg"
        unique_filename = f"{int_id}_{uuid.uuid4().hex[:4]}{file_ext}"
        destination = UPLOADS_DIR / unique_filename
        
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        saved_image_path = str(destination)
        public_image_url = f"http://localhost:8000/uploads/{unique_filename}"
    elif image_url and image_url.strip():
        saved_image_path = image_url.strip()
        public_image_url = image_url.strip()
    else:
        # Default placeholder if none provided
        public_image_url = "https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80"
        saved_image_path = public_image_url

    print(f"\n[API Evaluate] Ingesting Drishti Upload {int_id}: {asset_type} at ({latitude}, {longitude})")

    # Run Multi-Agent LangGraph Workflow
    try:
        workflow_output = run_watershed_workflow(
            intervention_id=int_id,
            asset_type=asset_type,
            latitude=latitude,
            longitude=longitude,
            date_built=date_built,
            image_path_or_url=saved_image_path
        )
    except Exception as e:
        print(f"[API Error] Workflow evaluation failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Multi-Agent evaluation encountered error: {str(e)}"
        )

    # Format record for storage and response
    new_record = {
        "id": int_id,
        "intervention_id": int_id,
        "asset_type": asset_type,
        "latitude": latitude,
        "longitude": longitude,
        "date_built": date_built,
        "status": "Evaluated",
        "claimed_cost_lakhs": 4.5 if asset_type == "Check Dam" else 2.5,
        "image_url": public_image_url,
        "terrain_type": workflow_output.get("topo_result", {}).get("reasoning", "Field Coordinate"),
        "slope_degrees": workflow_output.get("topo_result", {}).get("slope_degrees", 3.0),
        "dist_to_drainage_m": workflow_output.get("topo_result", {}).get("distance_to_drainage_m", 15.0),
        "status_color": workflow_output.get("status_color", "YELLOW"),
        "final_confidence_score": workflow_output.get("final_confidence_score", 50),
        "recommended_action": workflow_output.get("recommended_action", "Flag for Desk Review"),
        "agent_debate_log": workflow_output.get("agent_debate_log", []),
        "ecological_time_series": workflow_output.get("ecological_time_series", []),
        "vision_result": workflow_output.get("vision_result", {}),
        "topo_result": workflow_output.get("topo_result", {}),
        "satellite_result": workflow_output.get("satellite_result", {}),
        "climate_result": workflow_output.get("climate_result", {}),
    }

    # Persist record
    save_intervention(new_record)

    return new_record


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
